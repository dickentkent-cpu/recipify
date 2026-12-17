// Vercel Serverless Function: POST /api/ask
// Menjawab pertanyaan Asisten Masak di website dengan Gemini.
// API key TIDAK pernah dikirim ke browser: disimpan di Vercel sebagai
// Environment Variable GEMINI_API_KEY. Prompt-nya mengikuti recipify/assistant.py.

const DEFAULT_MODEL = 'gemini-3.6-flash';
const HISTORY_LIMIT = 10;
const MAX_QUESTION = 500;
const MAX_FIELD = 4000;
const TIMEOUT_MS = 50000;

// GET /api/ask → cek konfigurasi tanpa membocorkan key: ada key?, model apa?, versi Node,
// dan apakah Google menerima key + nama model ini.
async function check(res, key) {
  const model = process.env.GEMINI_MODEL || DEFAULT_MODEL;
  const out = { keySet: !!key, model, node: process.version, fetch: typeof fetch === 'function' };
  if (key && out.fetch) {
    try {
      const r = await fetch('https://generativelanguage.googleapis.com/v1beta/models/' + encodeURIComponent(model), { headers: { 'x-goog-api-key': key } });
      const d = await r.json().catch(() => ({}));
      out.gemini = r.ok ? 'OK: key dan model diterima' : 'Gemini ' + r.status + ': ' + String((d.error && d.error.message) || '').slice(0, 300);
    } catch (e) {
      out.gemini = 'Gagal menghubungi Gemini: ' + String((e.cause && e.cause.code) || e.message || e);
    }
  }
  res.setHeader('Cache-Control', 'no-store');
  return res.status(200).json(out);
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
  if (req.method === 'GET') return check(res, key);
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

  const model = process.env.GEMINI_MODEL || DEFAULT_MODEL;
  const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent`;
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), TIMEOUT_MS);
  try {
    const r = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'x-goog-api-key': key },
      body: JSON.stringify({
        systemInstruction: { parts: [{ text: buildSystemPrompt(recipe) }] },
        contents,
        generationConfig: { temperature: 0.4, maxOutputTokens: 600 }
      }),
      signal: ctrl.signal
    });
    const data = await r.json().catch(() => ({}));
    if (!r.ok) {
      const detail = (data && data.error && data.error.message) || '';
      console.warn('Gemini error', r.status, detail);
      const quota = r.status === 429;
      return res.status(quota ? 429 : 502).json({
        error: quota ? 'Kuota Gemini sedang habis.' : 'Layanan AI gagal menjawab (Gemini ' + r.status + ').',
        detail: detail.slice(0, 300)
      });
    }
    const parts = (((data.candidates || [])[0] || {}).content || {}).parts || [];
    const answer = parts.map((p) => p.text || '').join('').trim();
    return res.status(200).json({
      answer: answer || 'Maaf, aku belum bisa menjawab itu. Coba tanyakan dengan kalimat lain ya.'
    });
  } catch (e) {
    const why = e && e.name === 'AbortError'
      ? 'Gemini tidak menjawab dalam ' + TIMEOUT_MS / 1000 + ' detik'
      : String((e && (e.cause && e.cause.code)) || (e && e.message) || e);
    console.warn('Gemini request failed:', why);
    return res.status(504).json({ error: 'Koneksi ke layanan AI gagal (' + why + ').' });
  } finally {
    clearTimeout(timer);
  }
};
