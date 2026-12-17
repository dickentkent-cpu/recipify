// Vercel Serverless Function: POST /api/ask
// Menjawab pertanyaan Asisten Masak di website dengan Gemini.
// API key TIDAK pernah dikirim ke browser: disimpan di Vercel sebagai
// Environment Variable GEMINI_API_KEY. Prompt-nya mengikuti recipify/assistant.py.

// Urutan model: yang pertama dicoba dulu; kalau sedang ramai (503/429), error, atau lambat,
// otomatis pindah ke model berikutnya. Bisa diganti lewat env GEMINI_MODEL (pisahkan dengan koma).
const DEFAULT_MODELS = ['gemini-3.1-flash-lite', 'gemini-flash-lite-latest', 'gemini-3.5-flash-lite'];
const modelList = () => {
  const env = String(process.env.GEMINI_MODEL || '').split(',').map((s) => s.trim()).filter(Boolean);
  return env.length ? env : DEFAULT_MODELS;
};
const PER_MODEL_MS = 15000;
const HISTORY_LIMIT = 10;
const MAX_QUESTION = 500;
const MAX_FIELD = 4000;
const TIMEOUT_MS = 50000;

// GET /api/ask → cek konfigurasi tanpa membocorkan key: ada key?, model apa?, versi Node,
// dan apakah Google menerima key + nama model ini.
async function check(res, key, test) {
  const models = modelList(), model = models[0];
  const out = { keySet: !!key, models, node: process.version, fetch: typeof fetch === 'function' };
  if (key && out.fetch) {
    try {
      const r = await fetch('https://generativelanguage.googleapis.com/v1beta/models/' + encodeURIComponent(model), { headers: { 'x-goog-api-key': key } });
      const d = await r.json().catch(() => ({}));
      out.gemini = r.ok ? 'OK: key dan model diterima' : 'Gemini ' + r.status + ': ' + String((d.error && d.error.message) || '').slice(0, 300);
    } catch (e) {
      out.gemini = 'Gagal menghubungi Gemini: ' + String((e.cause && e.cause.code) || e.message || e);
    }
  }
  if (test && key && out.fetch) out.tesKecepatan = await speedTest(key, models);
  res.setHeader('Cache-Control', 'no-store');
  return res.status(200).json(out);
}

const errMsg = (d) => String((d && d.error && d.error.message) || '');
const textOf = (d) => ((((d && d.candidates) || [])[0] || {}).content || {}).parts
  ? d.candidates[0].content.parts.map((p) => p.text || '').join('').trim() : '';
const withLowThinking = (b) => Object.assign({}, b, { generationConfig: Object.assign({}, b.generationConfig, { thinkingConfig: { thinkingLevel: 'low' } }) });
const whyFailed = (e, ms) => (e && e.name === 'AbortError')
  ? 'Gemini tidak menjawab dalam ' + ms / 1000 + ' detik'
  : String((e && e.cause && e.cause.code) || (e && e.message) || e);

// Satu panggilan generateContent dengan batas waktu. Mengembalikan status, isi, dan lamanya.
async function generate(key, model, payload, timeoutMs) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  const t0 = Date.now();
  try {
    const r = await fetch('https://generativelanguage.googleapis.com/v1beta/models/' + encodeURIComponent(model) + ':generateContent', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'x-goog-api-key': key },
      body: JSON.stringify(payload),
      signal: ctrl.signal
    });
    const data = await r.json().catch(() => ({}));
    return { ok: r.ok, status: r.status, data, ms: Date.now() - t0 };
  } finally {
    clearTimeout(timer);
  }
}

// GET /api/ask?test=1 → ukur lama Gemini menjawab pertanyaan kecil, dengan dan tanpa "berpikir".
async function speedTest(key, models) {
  const base = withLowThinking({ contents: [{ role: 'user', parts: [{ text: 'Jawab satu kalimat: perlukah tempe digoreng sebelum ditumis?' }] }], generationConfig: { maxOutputTokens: 800 } });
  return Promise.all(models.map(async (model) => {
    const t0 = Date.now();
    try {
      let r = await generate(key, model, base, PER_MODEL_MS);
      if (r.status === 400 && /thinking/i.test(errMsg(r.data))) r = await generate(key, model, { contents: base.contents, generationConfig: { maxOutputTokens: 800 } }, PER_MODEL_MS);
      return { model, status: r.status, detik: +((Date.now() - t0) / 1000).toFixed(1), jawaban: r.ok ? textOf(r.data).slice(0, 120) : errMsg(r.data).slice(0, 160) };
    } catch (e) {
      return { model, gagal: whyFailed(e, PER_MODEL_MS), detik: +((Date.now() - t0) / 1000).toFixed(1) };
    }
  }));
}

const GUARDRAILS = `ATURAN:
1. Hanya jawab pertanyaan seputar memasak, terutama resep di atas (langkah, bahan, substitusi, teknik, waktu, kematangan, penyajian).
2. Jika pertanyaan di luar topik memasak, tolak dengan sopan dan ajak kembali ke resep.
3. Utamakan keamanan pangan: ingatkan ayam/daging/seafood harus matang sempurna, dan sebutkan risiko alergi (udang, telur, kacang, dll.) bila relevan.
4. Jangan mengarang isi resep. Jika informasi tidak ada di resep, katakan terus terang lalu beri saran umum yang aman.
5. Jawab singkat, maksimal 4 kalimat, dalam Bahasa Indonesia santai dan ramah. Jangan pakai format markdown.`;

const str = (v, max = MAX_FIELD) => String(v == null ? '' : v).slice(0, max);
const list = (v, n = 60) => (Array.isArray(v) ? v.slice(0, n).map((x) => str(x, 300)) : []);

function buildSystemPrompt(r) {
  const steps = list(r.steps, 40);
  const ingredients = list(r.ingredients, 60);
  const cur = Math.max(0, Math.min(steps.length - 1, Number(r.step) || 0));
  const owned = list(r.owned, 30).join(', ') || '-';
  const missing = r.mode === 'name'
    ? 'tidak diketahui (user mencari resep berdasarkan nama masakan)'
    : (list(r.missing, 30).join(', ') || 'tidak ada');
  const nutrition = str(r.nutrition, 300);
  return `Kamu adalah "Asisten Masak Recipify", asisten memasak yang membantu mahasiswa/anak kos.

RESEP YANG SEDANG DIMASAK: ${str(r.title, 200) || '-'}

BAHAN RESEP:
${ingredients.map((x) => '- ' + x).join('\n')}

LANGKAH-LANGKAH:
${steps.map((x, i) => `${i + 1}. ${x}`).join('\n')}

POSISI USER SAAT INI: langkah ${cur + 1} dari ${steps.length}
ISI LANGKAH SAAT INI: ${steps[cur] || '-'}

BAHAN YANG DIMILIKI USER: ${owned}
BAHAN YANG BELUM DIMILIKI USER: ${missing}
${nutrition ? `\nPERKIRAAN GIZI PER PORSI (estimasi dari TKPI Kemenkes, bukan angka pasti): ${nutrition}\n` : ''}
${GUARDRAILS}`;
}

module.exports = async function handler(req, res) {
  const key = process.env.GEMINI_API_KEY;
  if (req.method === 'GET') return check(res, key, /[?&]test=/.test(req.url || ''));
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'GET, POST');
    return res.status(405).json({ error: 'Pakai POST.' });
  }
  if (!key) return res.status(503).json({ error: 'GEMINI_API_KEY belum diatur di Vercel.' });

  let body = req.body;
  if (typeof body === 'string') { try { body = JSON.parse(body); } catch (e) { body = null; } }
  if (!body || typeof body !== 'object') return res.status(400).json({ error: 'Body harus JSON.' });

  const question = str(body.question, MAX_QUESTION).trim();
  const recipe = body.recipe || {};
  if (!question) return res.status(400).json({ error: 'Pertanyaan kosong.' });
  if (!Array.isArray(recipe.steps) || !recipe.steps.length) return res.status(400).json({ error: 'Resep tidak lengkap.' });

  // 10 pesan terakhir, diawali pesan user (sama seperti assistant.py)
  let history = (Array.isArray(body.history) ? body.history : [])
    .filter((m) => m && (m.role === 'user' || m.role === 'assistant'))
    .slice(-HISTORY_LIMIT)
    .map((m) => ({ role: m.role, text: str(m.content, 1500) }));
  while (history.length && history[0].role !== 'user') history = history.slice(1);

  const contents = history
    .map((m) => ({ role: m.role === 'assistant' ? 'model' : 'user', parts: [{ text: m.text }] }))
    .concat([{ role: 'user', parts: [{ text: question }] }]);

  const base = {
    systemInstruction: { parts: [{ text: buildSystemPrompt(recipe) }] },
    contents,
    generationConfig: { temperature: 0.4, maxOutputTokens: 800 }
  };
  const started = Date.now();
  let last = null;
  for (const model of modelList()) {
    const left = TIMEOUT_MS - (Date.now() - started);
    if (left < 3000) break;
    const limit = Math.min(PER_MODEL_MS, left);
    try {
      // Jawaban kita pendek, jadi minta Gemini tidak "berpikir" lama. Kalau model ini tidak
      // mengenal pengaturan itu (400), ulangi tanpa pengaturan tersebut.
      let r = await generate(key, model, withLowThinking(base), limit);
      if (r.status === 400 && /thinking/i.test(errMsg(r.data))) r = await generate(key, model, base, limit);
      console.log('Gemini', model, r.status, r.ms + 'ms', JSON.stringify((r.data && r.data.usageMetadata) || {}));
      if (r.ok) {
        return res.status(200).json({
          answer: textOf(r.data) || 'Maaf, aku belum bisa menjawab itu. Coba tanyakan dengan kalimat lain ya.',
          model
        });
      }
      last = { status: r.status, detail: errMsg(r.data) };
      console.warn('Gemini error', model, r.status, last.detail);
      // 400/401/403 = masalah key atau permintaan: model lain juga akan gagal
      if ([400, 401, 403].indexOf(r.status) >= 0) break;
    } catch (e) {
      last = { status: 504, detail: whyFailed(e, limit) };
      console.warn('Gemini request failed', model, last.detail);
    }
  }
  const quota = last && last.status === 429;
  return res.status(quota ? 429 : (last && last.status === 504 ? 504 : 502)).json({
    error: quota ? 'Kuota Gemini sedang habis.'
      : 'Layanan AI gagal menjawab' + (last ? ' (' + (last.status === 504 ? last.detail : 'Gemini ' + last.status) + ')' : '') + '.',
    detail: last ? String(last.detail).slice(0, 300) : ''
  });
};
