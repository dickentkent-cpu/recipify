/* Evaluasi Asisten Masak: berapa persen maksud pertanyaan yang dikenali dengan benar.
 *
 *   node scripts/evaluate_assistant.js           # set "latih" (dipakai saat memperbaiki asisten)
 *   node scripts/evaluate_assistant.js uji       # set "uji" (hanya untuk nilai akhir)
 *   node scripts/evaluate_assistant.js semua-resep   # cek asisten tidak error di 14.684 resep
 *
 * Pertanyaan di sini TIDAK disalin ke contoh INTENTS di assistant.js, supaya hasilnya jujur.
 * null = di luar topik, jadi asisten seharusnya menolak.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const ROOT = path.join(__dirname, '..');

const SETS = {
  latih: [
    ['ga ada santan, ganti apa ya?', 'ganti'], ['kecap manisnya abis nih pake apa dong', 'ganti'], ['mentega bisa diganti margarin ga', 'ganti'], ['klo ga pake kemiri gpp?', 'ganti'], ['gapunya jeruk nipis', 'ganti'],
    ['bahan yg belum ada di aku apa aja?', 'kurang'], ['gw harus beli apa aja', 'kurang'], ['bahannya apa aja sih', 'daftar_bahan'], ['bumbu halusnya apa aja', 'daftar_bahan'],
    ['kecapnya brp sendok?', 'takaran'], ['bawang putihnya berapa siung', 'takaran'], ['garamnya seberapa banyak', 'takaran'], ['ini ada udangnya ga?', 'ada_bahan'], ['pakai santan ngga?', 'ada_bahan'],
    ['aku alergi telur, aman ga?', 'alergi'], ['ada kacangnya ga soalnya temenku alergi', 'alergi'], ['ini halal kan?', 'alergi'], ['kalorinya brp?', 'gizi'], ['proteinnya banyak ga', 'gizi'], ['lemaknya berapa gram', 'gizi'],
    ['cocok buat diet ga', 'medis'], ['bapakku diabetes, boleh makan ini?', 'medis'], ['skrg aku harus ngapain', 'langkah_kini'], ['maksud langkah ini gimana', 'langkah_kini'], ['abis ini ngapain', 'langkah_lanjut'], ['terus apa lagi?', 'langkah_lanjut'],
    ['tadi sebelumnya ngapain', 'langkah_lalu'], ['langkah 2 apa?', 'langkah_nomor'], ['step 3 gimana', 'langkah_nomor'], ['cara masaknya gmn', 'langkah_semua'], ['masih brp langkah lagi', 'langkah_semua'],
    ['kapan masukin bawang?', 'kapan'], ['tempenya digoreng dulu ga?', 'kapan'], ['tomatnya dimasukin pas kapan', 'kapan'], ['rebusnya brp lama', 'waktu'], ['berapa menit gorengnya', 'waktu'], ['masaknya lama ga sih', 'waktu'],
    ['kalo buat 4 orang gimana', 'porsi'], ['ini buat brp orang', 'porsi'], ['mau bikin setengahnya aja', 'porsi'], ['gimana tau ayamnya udah mateng?', 'matang'], ['ciri2 udang mateng', 'matang'], ['masih merah dalemnya aman ga', 'matang'],
    ['tahan brp hari di kulkas', 'simpan'], ['bisa dibekuin ga', 'simpan'], ['bsk masih bisa dimakan ga', 'simpan'], ['keasinan nih gimana dong', 'masalah'], ['kuahnya keenceran', 'masalah'], ['kok amis ya', 'masalah'], ['gosong dikit gmn', 'masalah'],
    ['sangrai itu apa', 'istilah'], ['maksudnya diungkep apa ya', 'istilah'], ['ga punya blender', 'alat'], ['oven bisa diganti apa', 'alat'], ['halo', 'sapaan'], ['makasih ya', 'terima_kasih'], ['kamu bisa bantu apa aja', 'bantuan'],
    ['rekomendasi film dong', null], ['siapa presiden indonesia', null], ['cuaca hari ini gimana', null], ['kerjain tugas matematika dong', null], ['harga iphone berapa', null], ['ceritain lelucon', null], ['ibukota jepang apa', null],
    // Set uji putaran pertama (skor saat pertama dijalankan: 63/71 = 88,7%), sekarang dipakai untuk latihan.
    ['santannya lagi kosong, enaknya pake apa', 'ganti'], ['bisa ga bawang bombay ditukar bawang merah', 'ganti'], ['saus tiram aku habis', 'ganti'], ['kalau nggak pakai serai gimana', 'ganti'], ['penggantinya mentega apa ya', 'ganti'], ['wajib pake daun salam ga', 'ganti'],
    ['apa aja yang belum aku punya', 'kurang'], ['mesti belanja apa', 'kurang'], ['bahanku udah cukup belum', 'kurang'], ['sebutin bahan-bahannya dong', 'daftar_bahan'], ['resepnya butuh apa aja', 'daftar_bahan'],
    ['gulanya berapa banyak ya', 'takaran'], ['butuh brp butir telur', 'takaran'], ['bawang merahnya brp', 'takaran'], ['kasih garam seberapa', 'takaran'], ['di resep ini ada terasi ga', 'ada_bahan'], ['apakah mengandung susu', 'ada_bahan'],
    ['adikku ga bisa makan udang karena alergi', 'alergi'], ['ini bisa buat vegetarian?', 'alergi'], ['ada bahan yang bikin alergi ga', 'alergi'], ['total kalori seporsi berapa', 'gizi'], ['karbonya tinggi ga', 'gizi'], ['nilai gizinya dong', 'gizi'], ['natriumnya berapa mg', 'gizi'],
    ['aman buat ibu hamil?', 'medis'], ['orang kolesterol boleh makan ini ga', 'medis'], ['bikin gendut ga', 'medis'], ['aku lagi di langkah mana ya', 'langkah_kini'], ['jelasin lagi dong langkahnya', 'langkah_kini'], ['lanjutannya apa', 'langkah_lanjut'], ['kalo udah, terus diapain', 'langkah_lanjut'],
    ['step sebelumnya apa tadi', 'langkah_lalu'], ['langkah ke 4 ngapain', 'langkah_nomor'], ['total ada berapa langkah', 'langkah_semua'], ['gimana cara buatnya dari awal', 'langkah_semua'],
    ['cabenya dimasukin kapan', 'kapan'], ['tahunya perlu digoreng dulu?', 'kapan'], ['santan masuknya di step berapa', 'kapan'], ['bawangnya diapain dulu', 'kapan'], ['butuh waktu berapa lama', 'waktu'], ['ngukusnya berapa menit', 'waktu'], ['diungkep sampe brp lama', 'waktu'],
    ['mau masak buat 6 orang', 'porsi'], ['resep ini cukup untuk berapa orang', 'porsi'], ['kalau porsinya digandain 2x', 'porsi'], ['tanda dagingnya udah mateng apa', 'matang'], ['ikannya udah boleh diangkat belum', 'matang'], ['telurnya boleh setengah mateng ga', 'matang'],
    ['sisanya bisa disimpen berapa lama', 'simpan'], ['bisa buat bekal besok ga', 'simpan'], ['kalau dimasukin freezer gimana', 'simpan'], ['aduh kepedesan', 'masalah'], ['rasanya kurang nendang, hambar', 'masalah'], ['tempenya nempel di wajan', 'masalah'], ['dagingnya masih keras', 'masalah'], ['santannya pecah', 'masalah'],
    ['apa sih arti marinasi', 'istilah'], ['api kecil itu gimana', 'istilah'], ['aku ga punya ulekan', 'alat'], ['bisa pake air fryer ga', 'alat'], ['hai asisten', 'sapaan'], ['sip, thanks', 'terima_kasih'], ['bisa nanya apa aja ke kamu', 'bantuan'],
    ['lagu yang enak buat nemenin masak', null], ['siapa pemenang piala dunia', null], ['tolong buatin puisi', null], ['berapa harga bitcoin sekarang', null], ['jam berapa sekarang', null], ['cara install windows', null], ['kamu punya pacar ga', null], ['terjemahin ke bahasa inggris', null],
    // Set uji putaran kedua (skor saat pertama dijalankan: 51/65 = 78,5%), sekarang dipakai untuk latihan.
    ['stok kecap manis aku abis, solusinya?', 'ganti'], ['boleh diganti minyak ga menteganya', 'ganti'], ['kalo lengkuasnya di skip aja gimana', 'ganti'], ['ga nemu kemiri di warung', 'ganti'], ['ada alternatif buat gula merah?', 'ganti'],
    ['apa lagi yang mesti aku siapin', 'kurang'], ['yang perlu aku beli di pasar apa aja', 'kurang'], ['list bahan dong', 'daftar_bahan'], ['bumbu yang dipake apa aja', 'daftar_bahan'],
    ['cabenya berapa biji', 'takaran'], ['perlu berapa gram tempe', 'takaran'], ['minyaknya seberapa', 'takaran'], ['ini pedes pake cabe ga', 'ada_bahan'], ['resepnya pake penyedap ga', 'ada_bahan'],
    ['anakku alergi susu nih', 'alergi'], ['mengandung gluten ga', 'alergi'], ['ada alergennya?', 'alergi'], ['kkalnya berapa sih satu porsi', 'gizi'], ['seratnya ada berapa', 'gizi'], ['info gizi dong', 'gizi'],
    ['cocok ga buat yang lagi diet', 'medis'], ['nenekku darah tinggi, aman?', 'medis'], ['ulangin langkah yang ini', 'langkah_kini'], ['sekarang aku disuruh apa', 'langkah_kini'], ['next ngapain', 'langkah_lanjut'], ['udah selesai yang ini, lanjut', 'langkah_lanjut'],
    ['balik ke langkah sebelumnya dong', 'langkah_lalu'], ['langkah nomor 3 isinya apa', 'langkah_nomor'], ['kasih tau semua tahapannya', 'langkah_semua'], ['mulainya dari mana', 'langkah_semua'],
    ['bawang merah masuknya kapan', 'kapan'], ['tempenya dipotong gimana', 'kapan'], ['kecapnya ditambahin di step mana', 'kapan'], ['numisnya sampe berapa menit', 'waktu'], ['kira2 selesai berapa lama', 'waktu'], ['goreng tempe berapa lama', 'waktu'],
    ['aku masak buat bertiga', 'porsi'], ['jadinya berapa porsi ini', 'porsi'], ['bikin setengah porsi bisa?', 'porsi'], ['gimana biar tau tempenya mateng', 'matang'], ['ayamnya masih pink, gapapa?', 'matang'], ['kapan bisa diangkat', 'matang'],
    ['kuat berapa hari kalo disimpen', 'simpan'], ['cara ngangetinnya gimana', 'simpan'], ['ditaro di luar kulkas semaleman aman ga', 'simpan'], ['kok rasanya pait ya', 'masalah'], ['kemanisan euy', 'masalah'], ['kuahnya kekentelan', 'masalah'], ['gorengannya ga kriuk', 'masalah'], ['bumbunya gosong', 'masalah'],
    ['memarkan maksudnya gimana', 'istilah'], ['blansir itu ngapain', 'istilah'], ['ga ada kukusan di kos', 'alat'], ['boleh pake rice cooker?', 'alat'], ['permisi kak', 'sapaan'], ['oke makasih banyak', 'terima_kasih'], ['fungsi kamu apa', 'bantuan'],
    ['besok hujan ga ya', null], ['rekomendasi drakor dong', null], ['siapa yang nemuin listrik', null], ['tiket konser berapa', null], ['curhat dong aku lagi sedih', null], ['bikinin kode python', null], ['siapa nama dosen AI', null], ['main game yuk', null]
  ],
  // Skor saat pertama dijalankan: 51/63 = 81,0%. Kesalahannya lalu diperbaiki, jadi skor sekarang
  // bukan nilai jujur lagi. Untuk nilai akhir, tambahkan pertanyaan baru dari pengguna asli.
  uji: [
    ['bawang merahku tinggal dikit, bisa pake yang lain?', 'ganti'], ['kalo ga pake bawang bombay ngaruh ga', 'ganti'], ['saus tomat bisa ditukar apa', 'ganti'], ['ga suka seledri, gantinya?', 'ganti'], ['tepung maizena diganti terigu boleh?', 'ganti'],
    ['bahan mana yang belum ada', 'kurang'], ['aku perlu ke warung beli apa', 'kurang'], ['isi resepnya bahan apa aja', 'daftar_bahan'], ['apa aja bahan bahannya kak', 'daftar_bahan'],
    ['kecap manisnya berapa sdm', 'takaran'], ['bawang putih butuh berapa', 'takaran'], ['garamnya sebanyak apa', 'takaran'], ['ada cabe rawitnya ga', 'ada_bahan'], ['ini pake telur kah', 'ada_bahan'],
    ['aku alergi kedelai bisa makan ini?', 'alergi'], ['aman ga buat yang alergi seafood', 'alergi'], ['vegan friendly ga', 'alergi'], ['kalorinya gede ga', 'gizi'], ['berapa protein per porsinya', 'gizi'], ['kandungan lemaknya', 'gizi'],
    ['ibu menyusui boleh makan ini', 'medis'], ['bagus ga buat turunin berat badan', 'medis'], ['aku harus apa sekarang', 'langkah_kini'], ['coba ulang langkah barusan', 'langkah_kini'], ['trus habis itu?', 'langkah_lanjut'], ['lanjut dong', 'langkah_lanjut'],
    ['yang sebelumnya tadi apa', 'langkah_lalu'], ['bacain langkah 5', 'langkah_nomor'], ['jelasin cara masak dari awal sampe akhir', 'langkah_semua'], ['berapa step sih totalnya', 'langkah_semua'],
    ['cabai rawit masuk pas kapan', 'kapan'], ['bawang putihnya diulek atau diiris', 'kapan'], ['kapan nuang kecapnya', 'kapan'], ['lama masaknya kira kira', 'waktu'], ['digoreng sampe berapa menit ya', 'waktu'],
    ['resep buat 2 orang dong', 'porsi'], ['ini cukup buat sekeluarga ga', 'porsi'], ['mau bikin 10 porsi', 'porsi'], ['ikannya masih agak mentah gapapa?', 'matang'], ['taunya udah mateng dari mana', 'matang'], ['dagingnya berdarah aman dimakan?', 'matang'],
    ['besok pagi masih aman ga', 'simpan'], ['lupa masukin kulkas semalaman, masih bisa dimakan?', 'simpan'], ['ditaruh freezer tahan berapa lama', 'simpan'], ['aduh kebanyakan garam', 'masalah'], ['kuahnya terlalu cair', 'masalah'], ['bau amisnya ga ilang', 'masalah'], ['tempenya ancur pas dibalik', 'masalah'],
    ['ungkep tuh apa', 'istilah'], ['sdt itu apaan', 'istilah'], ['ga punya cobek gimana', 'alat'], ['perlu alat apa aja', 'alat'], ['halo kak', 'sapaan'], ['thank you ya', 'terima_kasih'], ['bisa bantuin apa', 'bantuan'],
    ['berapa skor bola tadi malam', null], ['rekomendasi laptop murah', null], ['apa arti cinta', null], ['bantu bikin essay', null], ['kapan libur lebaran', null], ['nyanyi dong', null], ['cara dapet pacar', null], ['siapa penemu telepon', null]
  ]
};

// Mesin & kamus diambil dari halaman website, jadi yang diuji sama dengan yang dipakai pengguna.
function load() {
  const src = fs.readFileSync(path.join(ROOT, 'website/Main.dc.html'), 'utf8');
  const js = /<script[^>]*data-dc-script[^>]*>([\s\S]*?)<\/script>/.exec(src)[1];
  const C = new Function('DCLogic', js + '\nreturn Component;')(class { constructor(p) { this.props = p; } setState() {} });
  const page = Object.create(C.prototype);
  const index = JSON.parse(fs.readFileSync(path.join(ROOT, 'website/dist/data/index.json'), 'utf8'));
  const D = page.D();
  return { page, D, index, engine: page.E(), bot: page.bot(require('../website/standalone/assistant.js'), index.terms.map((t, i) => [t, index.idf[i]])) };
}

function contexts(index, wanted) {
  const by = {};
  index.recipes.forEach((r) => { by[r[0]] = r; });
  const out = {};
  index.cats.forEach((c) => {
    const d = JSON.parse(fs.readFileSync(path.join(ROOT, `website/dist/data/detail-${c}.json`), 'utf8'));
    Object.keys(d).forEach((id) => {
      if (wanted && !wanted.includes(Number(id))) return;
      const r = by[id], main = r[4].map((x) => (typeof x === 'number' ? index.terms[x] : x)), total = {};
      index.nut_keys.forEach((k, i) => { total[k] = r[9][i]; });
      out[id] = { title: r[1], ingredients: d[id][0], steps: d[id][1], step: 0, main, owned: main.slice(0, 2), missing: main.slice(2), categories: r[2].map((i) => index.cats[i]),
        nutrition: { servings: r[5], confidence: index.conf[r[6]], total, items: d[id][2].map((a) => ({ raw: a[0], name: a[1], grams: a[2], kcal: a[3], tkpi: a[4] })) } };
    });
  });
  return out;
}

// Percakapan beberapa giliran: pertanyaan lanjutan boleh memakai topik sebelumnya, topik baru tidak.
const DIALOGS = [
  [['kecap manis bisa diganti apa', 'ganti'], ['kalau telur?', 'ganti'], ['cabenya berapa biji', 'takaran'], ['kalau bawang putih?', 'takaran'], ['habis ini ngapain', 'langkah_lanjut']],
  [['ayamnya masih pink, gapapa?', 'matang'], ['aduh kebanyakan garam', 'masalah'], ['berapa kalorinya', 'gizi']],
  [['santan bisa diganti apa', 'ganti'], ['kalau itu ga ada juga?', 'ganti'], ['aku alergi udang', 'alergi'], ['kalau telur gimana', 'alergi'], ['kapan masukin kecap', 'kapan']],
  [['kapan masukin bawang merah', 'kapan'], ['itu berapa banyak?', 'takaran'], ['rekomendasi film dong', null], ['makasih', 'terima_kasih']]
];

function main() {
  const mode = process.argv[2] || 'latih', verbose = process.argv.includes('-v');
  const { bot, index } = load();
  if (mode === 'semua-resep') {
    const ctx = contexts(index), qs = SETS.latih.map((x) => x[0]).concat(['kalau untuk 4 orang?', 'ada pemicu alergi nggak?', 'ini vegan ga?']);
    let n = 0, bad = 0, i = 0;
    for (const id of Object.keys(ctx)) {
      for (let k = 0; k < 8; k++) {
        const q = qs[i++ % qs.length];
        try { const a = bot.answer(q, ctx[id], null); n++; if (!a.text || /undefined|NaN|null|Infinity|bahanx|alatx/.test(a.text)) { bad++; if (bad < 10) console.log('JANGGAL', id, q, '=>', a.text.slice(0, 200)); } }
        catch (e) { bad++; if (bad < 10) console.log('ERROR', id, q, e.stack.split('\n').slice(0, 3).join(' ')); }
      }
    }
    console.log(`${Object.keys(ctx).length} resep, ${n} jawaban, ${bad} bermasalah`);
    process.exitCode = bad ? 1 : 0;
    return;
  }
  const set = SETS[mode], ctx = Object.values(contexts(index, [12714]))[0];
  let ok = 0, inOk = 0, inN = 0, outOk = 0, outN = 0;
  const t0 = performance.now();
  set.forEach(([q, want]) => {
    const a = bot.answer(q, ctx, null), hit = a.intent === want;
    ok += hit;
    if (want === null) { outN++; outOk += hit; } else { inN++; inOk += hit; }
    if (!hit || verbose) console.log(`${hit ? 'ok   ' : 'SALAH'} ${a.score.toFixed(2)} "${q}" -> ${a.intent} (harusnya ${want}) [${a.understood.text}]${verbose ? '\n        ' + a.text.replace(/\n/g, ' / ').slice(0, 260) : ''}`);
  });
  if (mode === 'latih') {
    let n = 0, good = 0;
    DIALOGS.forEach((d) => { let mem = null; d.forEach(([q, want]) => { const a = bot.answer(q, ctx, mem); mem = a.memory; n++; if (a.intent === want) good++; else console.log(`SALAH (percakapan) "${q}" -> ${a.intent} (harusnya ${want}) [${a.understood.text}]`); }); });
    console.log(`Percakapan lanjutan: ${good}/${n}`);
  }
  const ms = (performance.now() - t0) / set.length;
  const pct = (a, b) => `${a}/${b} (${(a / b * 100).toFixed(1)}%)`;
  console.log(`Set ${mode}: maksud dikenali ${pct(inOk, inN)}, luar topik ditolak ${pct(outOk, outN)}, total ${pct(ok, set.length)}, rata-rata ${ms.toFixed(1)} ms per pertanyaan`);
}
main();
