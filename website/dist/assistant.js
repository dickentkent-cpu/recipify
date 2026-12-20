/* Asisten Masak Recipify: menjawab pertanyaan TANPA API eksternal, langsung di browser.
 *
 * Cara kerja:
 *   1. Rapikan pertanyaan: huruf kecil, kamus bahasa gaul, perbaikan salah ketik.
 *   2. Kenali bahan yang disebut, lalu ganti dengan kata "bahanx" (mis. "santan" -> "bahanx").
 *   3. Kenali maksud (intent): TF-IDF kata + potongan huruf, lalu cosine similarity
 *      dengan contoh pertanyaan di INTENTS. Maksud dengan kemiripan tertinggi dipilih.
 *   4. Ambil jawaban dari resep yang sedang dibuka, data gizi TKPI, aturan pengganti,
 *      atau tips di bawah. Kalau kemiripan < MIN_SCORE, asisten mengaku belum bisa menjawab.
 *
 * Pemakaian: var bot = RecipifyAssistant.create({ normalizeIngredient, slang, substitutions, terms });
 *            bot.answer(pertanyaan, konteksResep, memori) -> { text, intent, score, memory }
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.RecipifyAssistant = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var MIN_SCORE = 0.42;      // di bawah ini dianggap tidak dikenali
  var TYPO_RATIO = 80;       // kemiripan ejaan minimum (0-100) untuk kata kunci

  // Contoh pertanyaan tiap maksud. Tambah contoh di sini kalau ada kalimat yang belum dikenali.
  var INTENTS = {
    ganti: ['bahanx bisa diganti apa', 'ganti bahanx pakai apa', 'pengganti bahanx', 'tidak ada bahanx ganti apa', 'tidak punya bahanx bagaimana', 'bahanx habis pakai apa', 'bahanx aku habis', 'bahanx bisa ditukar apa', 'bahanx tinggal sedikit bisa pakai yang lain',
      'boleh pakai bahanx sebagai ganti', 'kalau tidak ada bahanx', 'alternatif bahanx', 'substitusi bahanx', 'boleh tidak pakai bahanx', 'tanpa bahanx bisa tidak', 'bahanx boleh dilewati',
      'kalau tidak pakai bahanx', 'tidak pakai bahanx tidak apa apa', 'harus pakai bahanx', 'wajib pakai bahanx', 'bahanx diganti bahanx bisa tidak', 'skip bahanx boleh', 'bahan pengganti apa'],
    kurang: ['aku kurang bahan apa', 'bahan apa yang kurang', 'bahan yang belum aku punya', 'apa saja yang harus dibeli', 'perlu beli apa lagi', 'apa lagi yang harus disiapkan', 'harus siapkan apa', 'yang belum ada apa saja', 'bahan aku sudah lengkap belum', 'bahan sudah cukup belum', 'daftar belanja'],
    daftar_bahan: ['bahannya apa saja', 'sebutkan semua bahan', 'daftar bahan resep ini', 'daftar bahan', 'butuh bahan apa saja', 'resep ini pakai bahan apa', 'bahan bahan yang diperlukan', 'bumbunya apa saja', 'bumbu halus apa saja'],
    takaran: ['bahanx berapa banyak', 'berapa takaran bahanx', 'bahanx berapa sendok', 'bahanx berapa gram', 'butuh berapa bahanx', 'berapa siung bahanx', 'jumlah bahanx berapa', 'pakai bahanx berapa butir',
      'seberapa banyak bahanx', 'bahanx sebanyak apa', 'berapa lembar bahanx', 'berapa sdm bahanx', 'bahanx berapa', 'bahanx berapa buah', 'ukuran bahanx berapa'],
    ada_bahan: ['ada bahanx tidak', 'ini pakai bahanx tidak', 'resep ini mengandung bahanx', 'apakah ada bahanx', 'ada kandungan bahanx', 'di resep ini ada bahanx', 'pakai bahanx atau tidak'],
    alergi: ['aku alergi bahanx', 'alergi bahanx aman tidak', 'ada alergen apa', 'aman untuk yang alergi', 'resep ini bikin alergi tidak', 'bahan pemicu alergi', 'cocok untuk penderita alergi bahanx', 'alergen di resep ini',
      'apakah ini halal', 'cocok untuk vegetarian', 'ini vegan tidak'],
    gizi: ['berapa kalorinya', 'kalori per porsi', 'kandungan gizi', 'proteinnya berapa', 'lemaknya banyak tidak', 'karbohidratnya berapa', 'berapa gram protein', 'nutrisi masakan ini', 'seratnya berapa', 'natriumnya tinggi tidak',
      'berapa kkal', 'tinggi protein tidak', 'kalsium dan zat besi', 'nilai gizi resep ini', 'protein bahanx berapa', 'kalori bahanx berapa'],
    medis: ['cocok untuk diet', 'aman untuk penderita diabetes', 'boleh untuk ibu hamil', 'bikin gemuk tidak', 'untuk menurunkan berat badan', 'aman untuk kolesterol', 'baik untuk darah tinggi', 'boleh untuk bayi', 'aman untuk asam urat', 'cocok untuk penderita maag',
      'sehat tidak', 'boleh dimakan orang sakit', 'boleh untuk anak kecil'],
    langkah_kini: ['sekarang ngapain', 'langkah sekarang apa', 'ini langkah apa', 'ulangi langkahnya', 'ulangi langkah barusan', 'jelaskan langkah ini', 'maksud langkah ini apa', 'aku sampai langkah mana', 'lagi di langkah berapa', 'langkah ini bagaimana'],
    langkah_lanjut: ['habis ini ngapain', 'langkah selanjutnya apa', 'setelah ini apa', 'terus apa lagi', 'berikutnya ngapain', 'lanjut apa', 'sesudah ini diapakan', 'kalau sudah lalu apa', 'next step'],
    langkah_lalu: ['langkah sebelumnya apa', 'tadi langkahnya apa', 'sebelum ini ngapain', 'kembali ke langkah sebelumnya'],
    langkah_nomor: ['langkah angkax apa', 'langkah ke angkax bagaimana', 'isi langkah angkax', 'step angkax apa'],
    langkah_semua: ['ada berapa langkah', 'semua langkah', 'sebutkan semua langkah', 'kasih tahu semua langkah', 'cara masaknya bagaimana', 'jelaskan cara masak dari awal sampai akhir', 'ringkas cara membuatnya', 'bagaimana cara bikin resep ini', 'masih berapa langkah lagi', 'urutan memasaknya', 'langkah pertama apa', 'mulai dari mana'],
    kapan: ['kapan masukkan bahanx', 'kapan tuang bahanx', 'bahanx diulek atau diiris', 'bahanx dimasukkan kapan', 'bahanx masuk di langkah berapa', 'bahanx diapakan', 'bahanx dipakai di langkah mana', 'kapan tambah bahanx', 'bahanx digoreng dulu tidak', 'bahanx perlu direbus dulu',
      'bahanx diapain', 'cara mengolah bahanx', 'bahanx dipotong bagaimana', 'bahanx untuk apa', 'bahanx harus ditumis dulu'],
    waktu: ['berapa lama masaknya', 'berapa menit', 'selesai berapa lama', 'jadinya berapa lama', 'berapa lama direbus', 'berapa lama digoreng', 'masaknya lama tidak', 'total waktu memasak', 'berapa lama dikukus', 'diungkep berapa lama', 'durasi memasak', 'tumis berapa menit', 'berapa jam',
      'bahanx direbus berapa lama', 'bahanx digoreng berapa menit', 'marinasi berapa lama'],
    porsi: ['untuk berapa orang', 'ini berapa porsi', 'kalau untuk angkax orang', 'kalau angkax porsi bagaimana', 'takaran untuk angkax porsi', 'mau bikin setengah resep', 'kalau dua kali lipat', 'cukup untuk angkax orang tidak',
      'ubah porsi jadi angkax', 'masak buat angkax orang', 'resep ini jadi berapa porsi', 'kalau untuk sendiri', 'bahanx berapa untuk angkax orang'],
    matang: ['bagaimana tahu sudah matang', 'tahu sudah matang dari mana', 'ciri ciri matang', 'bahanx sudah matang belum', 'tanda bahanx matang', 'kapan bahanx dianggap matang', 'bagaimana tahu bahanx matang', 'bahanx masih mentah tidak', 'boleh setengah matang',
      'suhu matang berapa', 'bahanx masih merah aman tidak', 'kapan diangkat', 'sudah boleh diangkat belum'],
    simpan: ['tahan berapa lama di kulkas', 'bagaimana cara menyimpan', 'bisa disimpan berapa hari', 'sisa masakan simpan di mana', 'boleh dibekukan', 'bisa masuk freezer', 'masih aman dimakan besok', 'cara menghangatkan lagi',
      'tahan berapa hari', 'basi tidak kalau didiamkan', 'bahanx disimpan bagaimana', 'bisa untuk bekal besok', 'bisa untuk stok'],
    masalah: ['masakanku keasinan bagaimana', 'terlalu asin', 'kepedasan cara mengurangi', 'kurang asin', 'rasanya hambar', 'terlalu manis', 'kuahnya terlalu encer', 'kuah terlalu kental', 'gosong bagaimana', 'bau amis', 'lengket di wajan',
      'bahanx alot', 'bahanx keras', 'rasanya pahit', 'terlalu asam', 'terlalu pedas', 'bahanx lembek hancur', 'tidak renyah', 'cara menghilangkan bau bahanx', 'santan pecah', 'minyak meletup', 'terlalu berminyak', 'gagal bagaimana'],
    istilah: ['apa itu istilahx', 'istilahx itu apa', 'maksudnya istilahx', 'arti istilahx', 'cara istilahx bagaimana', 'istilahx itu bagaimana', 'apa maksud istilahx', 'apa bedanya istilahx'],
    alat: ['tidak punya alatx', 'alatx diganti apa', 'kalau tidak ada alatx bagaimana', 'bisa tanpa alatx', 'harus pakai alatx', 'pengganti alatx', 'pakai alatx bisa tidak', 'alat apa saja yang dibutuhkan'],
    sapaan: ['halo', 'hai', 'hi', 'selamat pagi', 'selamat malam', 'assalamualaikum', 'permisi'],
    terima_kasih: ['terima kasih', 'makasih ya', 'thank you', 'oke sip', 'mantap makasih', 'siap terima kasih'],
    bantuan: ['kamu bisa apa', 'bisa tanya apa saja', 'bantuan', 'kamu siapa', 'cara pakai asisten', 'contoh pertanyaan', 'kamu bisa bantu apa']
  };

  // Bahasa gaul / variasi kata tanya -> bentuk yang dipakai di contoh INTENTS.
  var CHAT_SLANG = {
    ga: 'tidak', gak: 'tidak', nggak: 'tidak', ngga: 'tidak', enggak: 'tidak', engga: 'tidak', kagak: 'tidak', ndak: 'tidak', gk: 'tidak', tdk: 'tidak', tak: 'tidak', g: 'tidak', no: 'tidak',
    gapunya: 'tidak punya', gaada: 'tidak ada', gada: 'tidak ada', gausah: 'tidak usah', gabisa: 'tidak bisa', gaboleh: 'tidak boleh', nggaada: 'tidak ada',
    gimana: 'bagaimana', gmn: 'bagaimana', gmna: 'bagaimana', gimna: 'bagaimana', bgmn: 'bagaimana', caranya: 'cara',
    brp: 'berapa', brapa: 'berapa', brpa: 'berapa', berapaan: 'berapa', kpn: 'kapan', apaan: 'apa', apa2: 'apa saja', aja: 'saja', aj: 'saja', doang: 'saja', ngapa: 'kenapa',
    udah: 'sudah', udh: 'sudah', dah: 'sudah', sdh: 'sudah', blm: 'belum', belom: 'belum', abis: 'habis', hbs: 'habis', abisin: 'habis', kalo: 'kalau', klo: 'kalau', kl: 'kalau', klu: 'kalau', misal: 'kalau', misalnya: 'kalau',
    pake: 'pakai', pk: 'pakai', make: 'pakai', dipake: 'dipakai', buat: 'untuk', bwt: 'untuk', utk: 'untuk', bt: 'untuk', bisakah: 'bisa', bs: 'bisa', dgn: 'dengan', sm: 'sama', trus: 'terus', trs: 'terus', terusin: 'lanjut',
    gw: 'aku', gue: 'aku', gua: 'aku', saya: 'aku', sy: 'aku', ane: 'aku', org: 'orang', orng: 'orang', bikin: 'bikin', buatnya: 'membuatnya', skrg: 'sekarang', skrng: 'sekarang', bsk: 'besok', lg: 'lagi', jg: 'juga', yg: 'yang', dr: 'dari', dlu: 'dulu', dl: 'dulu', krn: 'karena',
    ngapain: 'ngapain', ngapa2: 'ngapain', diapain: 'diapakan', masukin: 'masukkan', masukan: 'masukkan', dimasukin: 'dimasukkan', nambahin: 'tambah', tambahin: 'tambah', nyimpen: 'menyimpan', nyimpan: 'menyimpan', simpen: 'simpan', disimpen: 'disimpan', ngangetin: 'menghangatkan', angetin: 'menghangatkan', panasin: 'menghangatkan',
    mateng: 'matang', mateg: 'matang', mentahan: 'mentah', gantinya: 'pengganti', gantiin: 'ganti', digantiin: 'diganti', diganti2: 'diganti', lewatin: 'dilewati', skip: 'skip', beliin: 'beli', dibeli: 'beli', belinya: 'beli',
    makasi: 'terima kasih', makasih: 'terima kasih', mksh: 'terima kasih', thanks: 'terima kasih', thx: 'terima kasih', tq: 'terima kasih', tengkyu: 'terima kasih', halo: 'halo', hallo: 'halo', hello: 'halo', hai: 'halo', hi: 'halo', hey: 'halo', hei: 'halo',
    lama2: 'lama', mnt: 'menit', mins: 'menit', step: 'langkah', tahap: 'langkah', tahapan: 'langkah', kalorinya: 'kalori', kal: 'kalori', kkal: 'kalori', cal: 'kalori', karbo: 'karbohidrat', karbonya: 'karbohidrat',
    bgt: 'sekali', banget: 'sekali', bngt: 'sekali', gosongg: 'gosong', anyep: 'hambar', ambyar: 'hancur', bonyok: 'hancur', benyek: 'lembek', cair: 'encer', kepedesan: 'terlalu pedas', kepedasan: 'terlalu pedas', pedes: 'pedas', keasinan: 'terlalu asin', kemanisan: 'terlalu manis', keasaman: 'terlalu asam', kecut: 'asam', keenceran: 'terlalu encer', kekentalan: 'terlalu kental', kematengan: 'gosong',
    dikit: 'sedikit', nuang: 'tuang', menuang: 'tuang', ancur: 'hancur', taunya: 'mengetahui', tau: 'tahu', tuh: 'itu', nemu: 'punya', ketemu: 'punya', menemukan: 'punya', list: 'daftar', siapin: 'disiapkan', siapkan: 'disiapkan', kekentelan: 'terlalu kental', kriuk: 'renyah', garing: 'renyah', crispy: 'renyah', pink: 'merah', kasih: 'kasih', ngangetin: 'menghangatkan', hangatin: 'menghangatkan', numis: 'ditumis', nggoreng: 'digoreng', goreng: 'digoreng', rebus: 'direbus', ngerebus: 'direbus', ngukus: 'dikukus', sampe: 'sampai', semaleman: 'semalaman', ditaro: 'ditaruh', balik: 'kembali', ditambahin: 'ditambah', kosong: 'habis', gendut: 'gemuk', gendutin: 'gemuk', lanjutannya: 'lanjut', lanjutan: 'lanjut', nempel: 'lengket', menempel: 'lengket', gpp: 'tidak apa apa', gapapa: 'tidak apa apa', seporsi: 'satu porsi', berdua: 'untuk 2 orang', bertiga: 'untuk 3 orang', berempat: 'untuk 4 orang', berlima: 'untuk 5 orang', separo: 'setengah', separuh: 'setengah', ortu: 'orang'
  };
  // Kata pengisi: tidak membantu mengenali maksud.
  var FILLER = new Set('ya yah dong deh sih nih tuh kok kan lah loh lho kak bang min mas mbak bro sis gan eh oh hmm wah nah tolong please mau tanya nanya kira kiranya enaknya sebaiknya itu ini yang nya di ke dan'.split(' '));
  var NUMBERS = { satu: 1, sendiri: 1, sendirian: 1, dua: 2, tiga: 3, empat: 4, lima: 5, enam: 6, tujuh: 7, delapan: 8, sembilan: 9, sepuluh: 10 };

  // Kelompok alergen: pola dicari di daftar bahan dan langkah.
  var ALLERGENS = [
    ['telur', /\b(telur|mayones|mayonaise|kocokan telur)\b/], ['udang dan makanan laut bercangkang', /\b(udang|ebi|rebon|terasi|petis|kepiting|rajungan|cumi|kerang|tiram|lobster|seafood)\b/],
    ['ikan', /\b(ikan|teri|tuna|tongkol|salmon|bandeng|pindang|kakap|dori|lele|nila|gurame|kembung|cakalang|sarden|bakso ikan)\b/],
    ['susu', /\b(susu|keju|mentega|butter|krim|cream|yogurt|yoghurt|margarin)\b/], ['kacang', /\b(kacang|mete|almond|kenari)\b/],
    ['kedelai', /\b(kedelai|tahu|tempe|kecap|tauco|oncom|miso)\b/], ['gandum (gluten)', /\b(terigu|tepung bumbu|tepung serbaguna|tepung roti|panir|roti|mi|mie|pasta|makaroni|kecap|biskuit|kulit lumpia|kulit pangsit)\b/], ['wijen', /\bwijen\b/]
  ];
  var ALLERGY_WORDS = { telur: 0, udang: 1, seafood: 1, kepiting: 1, cumi: 1, kerang: 1, ebi: 1, terasi: 1, ikan: 2, teri: 2, tuna: 2, tongkol: 2, susu: 3, laktosa: 3, keju: 3, mentega: 3, kacang: 4, kedelai: 5, kedele: 5, gluten: 6, gandum: 6, terigu: 6, wijen: 7 };
  var MEAT = /\b(ayam|bebek|daging|sapi|kambing|babi|iga|bakso|sosis|kornet|ati|ampela|hati|paru|babat|usus|ceker|udang|ebi|rebon|terasi|petis|kepiting|cumi|kerang|tiram|ikan|teri|tuna|tongkol|salmon|bandeng|pindang|kakap|lele|nila|gurame|kembung|cakalang|kaldu|royco|masako)\b/;
  var ANIMAL = /\b(telur|susu|keju|mentega|butter|krim|cream|yogurt|madu|mayones)\b/;

  // Suhu & penyimpanan mengikuti anjuran USDA / FoodSafety.gov.
  var DONENESS = {
    ayam: 'Ayam matang kalau cairan yang keluar sudah bening dan dagingnya tidak merah muda lagi, termasuk di dekat tulang. Kalau punya termometer, suhu bagian paling tebalnya minimal 74°C. Ayam tidak aman dimakan setengah matang.',
    sapi: 'Daging sapi atau kambing potongan utuh aman di suhu 63°C lalu didiamkan 3 menit. Kalau dicincang atau digiling, harus matang sampai dalam, minimal 71°C dan tidak merah lagi. Untuk semur atau gulai, tandanya daging sudah empuk saat ditusuk garpu.',
    ikan: 'Ikan matang kalau dagingnya sudah tidak bening dan mudah terlepas saat ditusuk garpu. Kalau punya termometer, suhunya minimal 63°C.',
    udang: 'Udang matang kalau kulitnya kemerahan dan dagingnya putih, tidak bening lagi. Jangan dimasak terlalu lama karena jadi alot.',
    telur: 'Telur paling aman kalau putih dan kuningnya sudah padat. Untuk masakan campur telur, masak sampai tidak ada bagian yang cair.',
    tahu: 'Tahu dan tempe matang kalau sudah panas sampai ke dalam. Kalau digoreng, tandanya permukaannya kuning keemasan.'
  };
  DONENESS.kambing = DONENESS.sapi; DONENESS.tempe = DONENESS.tahu;
  var PROTEIN = [['udang', /\b(udang|cumi|kerang|kepiting)\b/], ['ikan', /\b(ikan|tuna|tongkol|salmon|bandeng|kakap|lele|nila|gurame|kembung)\b/], ['ayam', /\b(ayam|bebek)\b/], ['kambing', /\bkambing\b/], ['sapi', /\b(sapi|daging|iga|bakso)\b/], ['telur', /\btelur\b/], ['tempe', /\btempe\b/], ['tahu', /\btahu\b/]];

  // Pola "tahu" = makanan, kecuali di kalimat "gimana tahu sudah matang" (tahu = mengetahui).
  var KNOW_RE = /\b(bagaimana|cara|biar|supaya|untuk|bisa) tahu\b/;

  var PROBLEMS = [
    [/(kebanyakan|terlalu banyak) (garam|kecap asin)/, 'Kalau keasinan, tambahkan air atau santan kalau masakannya berkuah, atau tambah bahan utama dan sayur kalau ditumis. Sedikit gula atau perasan jeruk nipis bisa menyeimbangkan rasa, tapi tidak menghilangkan garamnya.'],
    [/(kebanyakan|terlalu banyak) (cabai|cabe|lada|merica)/, 'Kalau kepedasan, tambahkan santan, kecap manis, atau sedikit gula. Menambah bahan utama juga membantu.'],
    [/(kebanyakan|terlalu banyak) (gula|kecap)/, 'Kalau kemanisan, seimbangkan dengan sedikit garam atau perasan jeruk nipis, atau tambah air dan bahan utamanya.'],
    [/(kebanyakan|terlalu banyak) (air|kuah)/, 'Masak lagi tanpa tutup dengan api kecil sampai airnya menyusut.'],
    [/kurang (asin|rasa|gurih)|hambar|tawar/, 'Kalau kurang rasa, tambahkan garam sedikit demi sedikit, aduk, lalu cicipi lagi. Sedikit gula atau perasan jeruk nipis juga bisa membuat rasanya lebih keluar.'],
    [/kurang pedas/, 'Tambahkan cabai rawit yang diulek atau bubuk cabai sedikit demi sedikit, lalu masak sebentar supaya tidak langu.'],
    [/kurang manis/, 'Tambahkan gula atau kecap manis sedikit demi sedikit, lalu cicipi lagi.'],
    [/asin/, 'Kalau keasinan, tambahkan air atau santan kalau masakannya berkuah, atau tambah bahan utama dan sayur kalau ditumis. Sedikit gula atau perasan jeruk nipis bisa menyeimbangkan rasa, tapi tidak menghilangkan garamnya.'],
    [/pedas/, 'Kalau kepedasan, tambahkan santan, kecap manis, atau sedikit gula. Menambah bahan utama juga membantu. Saat makan, susu lebih meredakan pedas daripada air putih.'],
    [/manis/, 'Kalau kemanisan, seimbangkan dengan sedikit garam atau perasan jeruk nipis, atau tambah air dan bahan utamanya.'],
    [/asam/, 'Kalau keasaman, tambahkan sedikit gula, lalu cicipi lagi. Untuk masakan berkuah, tambah air juga membantu.'],
    [/pahit/, 'Rasa pahit biasanya dari bumbu yang gosong. Kalau baru sedikit, pindahkan bagian yang tidak gosong ke wajan bersih. Kalau bumbunya sudah hitam, lebih baik bumbunya diulang.'],
    [/gosong|hangus/, 'Matikan api, lalu pindahkan bagian yang tidak gosong ke wajan lain tanpa mengerok dasarnya. Lanjutkan dengan api kecil. Bagian yang hitam sebaiknya dibuang.'],
    [/encer/, 'Masak lagi tanpa tutup dengan api kecil sampai airnya menyusut. Mau cepat? Larutkan 1 sdt maizena dengan sedikit air dingin, tuang sambil diaduk sampai mengental.'],
    [/kental/, 'Tambahkan air panas atau kaldu sedikit demi sedikit sambil diaduk, lalu cicipi lagi rasanya.'],
    [/amis|bau/, 'Lumuri bahan dengan perasan jeruk nipis dan sedikit garam, diamkan sekitar 10 menit, lalu bilas. Jahe, serai, dan daun jeruk juga membantu. Kalau baunya busuk atau teksturnya berlendir, jangan dimasak.'],
    [/santan.*pecah|pecah.*santan/, 'Pakai api kecil dan aduk terus setelah santan masuk, jangan sampai mendidih besar. Santan yang pecah masih bisa dimakan, hanya tampilannya kurang halus.'],
    [/lengket/, 'Panaskan wajan dulu, baru tuang minyak, lalu masukkan bahan dalam keadaan kering. Jangan langsung dibalik; tunggu sampai bagian bawahnya kering dan mudah lepas.'],
    [/alot|keras/, 'Untuk daging, masak lebih lama dengan api kecil dan wajan tertutup, tambah air kalau menyusut. Untuk udang dan cumi justru sebaliknya: alot karena terlalu lama dimasak.'],
    [/lembek|hancur/, 'Kurangi mengaduk dan masukkan bahan yang mudah hancur paling akhir. Tahu dan tempe bisa digoreng sebentar dulu supaya lebih kokoh.'],
    [/renyah|kriuk|garing/, 'Keringkan bahan dulu, pakai minyak yang sudah panas, dan jangan menggoreng terlalu banyak sekaligus. Setelah diangkat, tiriskan dan jangan langsung ditutup.'],
    [/meletup|meletus|nyiprat|cipratan/, 'Keringkan bahan sebelum digoreng, kecilkan api, dan pakai tutup wajan sebagai pelindung. Jangan pernah menyiram minyak panas dengan air.'],
    [/berminyak/, 'Tiriskan di tisu dapur atau saringan. Minyak yang kurang panas membuat makanan menyerap lebih banyak minyak, jadi pastikan minyaknya panas sebelum menggoreng.']
  ];

  var TERMS = {
    sangrai: 'Sangrai artinya memanaskan bahan di wajan tanpa minyak sambil diaduk sampai harum, biasanya untuk kemiri, ketumbar, atau kelapa.',
    ungkep: 'Ungkep artinya memasak bahan bersama bumbu dan sedikit air di wajan tertutup dengan api kecil sampai bumbu meresap dan airnya menyusut.',
    marinasi: 'Marinasi artinya merendam bahan dalam bumbu supaya meresap sebelum dimasak. Simpan di kulkas selama marinasi, jangan di suhu ruang.',
    geprek: 'Geprek artinya memukul atau menekan bahan sampai memar atau pecah, misalnya bawang, serai, atau ayam goreng.',
    memarkan: 'Memarkan artinya menekan atau memukul bahan sampai agak pecah supaya aromanya keluar, misalnya serai, jahe, dan lengkuas.',
    tumis: 'Menumis artinya memasak dengan sedikit minyak di wajan sambil diaduk, biasanya sampai bumbunya harum.',
    blansir: 'Blansir artinya merebus bahan sebentar, lalu langsung memindahkannya ke air dingin supaya warna dan teksturnya terjaga.',
    ulek: 'Ulek artinya menghaluskan bumbu dengan cobek. Blender atau chopper bisa dipakai sebagai gantinya.',
    kukus: 'Mengukus artinya memasak dengan uap air panas. Masukkan bahan setelah airnya mendidih.',
    tiriskan: 'Tiriskan artinya mengangkat bahan lalu membiarkan minyak atau airnya turun dulu, misalnya di saringan.',
    'api kecil': 'Api kecil artinya nyala paling rendah, sehingga masakan hanya bergelembung pelan. Cocok untuk santan, ungkep, dan daging.',
    'bumbu halus': 'Bumbu halus adalah campuran bumbu yang diulek atau diblender sampai lembut sebelum ditumis.',
    'api sedang': 'Api sedang artinya nyala di tengah-tengah. Cocok untuk menumis dan menggoreng supaya bagian dalam ikut matang.',
    sejumput: 'Sejumput adalah takaran sebanyak yang bisa diambil dengan ujung ibu jari dan telunjuk.',
    secukupnya: 'Secukupnya artinya mengikuti selera. Mulai dari sedikit, cicipi, lalu tambah kalau masih kurang.',
    sdm: 'Sdm adalah sendok makan, sekitar 15 ml.', sdt: 'Sdt adalah sendok teh, sekitar 5 ml.'
  };
  var TOOLS = {
    blender: 'Tanpa blender, bumbu bisa diulek dengan cobek atau dicincang sehalus mungkin.', chopper: 'Tanpa chopper, cincang bahannya dengan pisau sampai halus.',
    cobek: 'Tanpa cobek, haluskan bumbu dengan blender atau chopper dan sedikit minyak. Bisa juga dicincang halus.', ulekan: 'Tanpa ulekan, haluskan bumbu dengan blender atau chopper. Bisa juga dicincang halus.',
    oven: 'Tanpa oven, banyak masakan bisa dipanggang di teflon dengan api kecil sambil ditutup dan dibalik. Hasilnya tidak sekering oven.', kukusan: 'Tanpa kukusan, taruh saringan atau piring tahan panas di atas mangkuk kecil dalam panci berisi sedikit air, lalu tutup.',
    teflon: 'Tanpa teflon, pakai wajan biasa. Panaskan wajan dulu, baru tuang minyak, supaya tidak lengket.', wajan: 'Tanpa wajan, panci berdasar tebal atau teflon bisa dipakai.', presto: 'Tanpa panci presto, rebus dengan api kecil dan panci tertutup lebih lama, tambah air kalau menyusut.',
    termometer: 'Tanpa termometer, potong bagian paling tebal: pastikan tidak merah muda dan cairannya bening.', 'rice cooker': 'Rice cooker bisa dipakai untuk merebus atau mengukus, tapi kurang cocok untuk menumis dengan api besar.',
    'air fryer': 'Air fryer bisa menggantikan goreng: olesi sedikit minyak dan balik di tengah waktu. Cek kematangannya karena waktunya berbeda dari resep.', microwave: 'Microwave cocok untuk menghangatkan. Untuk memasak daging mentah, kompor lebih merata matangnya.'
  };
  var TOOL_ALIAS = { penggorengan: 'wajan', dandang: 'kukusan', steamer: 'kukusan', pengukus: 'kukusan', cowet: 'cobek', magicom: 'rice cooker', magiccom: 'rice cooker', ricecooker: 'rice cooker', airfryer: 'air fryer', ulegan: 'ulekan' };
  var TERM_ALIAS = { disangrai: 'sangrai', menyangrai: 'sangrai', diungkep: 'ungkep', mengungkep: 'ungkep', dimarinasi: 'marinasi', marinate: 'marinasi', marinade: 'marinasi', digeprek: 'geprek', dimemarkan: 'memarkan', memar: 'memarkan', menumis: 'tumis', ditumis: 'tumis', diblansir: 'blansir', diulek: 'ulek', mengulek: 'ulek', mengukus: 'kukus', dikukus: 'kukus', ditiriskan: 'tiriskan', tirisin: 'tiriskan' };

  var NUTRIENTS = [
    ['energi_kkal', /kalori|energi/, 'kalori', 'kkal', 0], ['protein_g', /protein/, 'protein', 'g', 1], ['lemak_g', /lemak/, 'lemak', 'g', 1], ['karbohidrat_g', /karbohidrat/, 'karbohidrat', 'g', 1],
    ['serat_g', /serat/, 'serat', 'g', 1], ['kalsium_mg', /kalsium/, 'kalsium', 'mg', 0], ['besi_mg', /besi/, 'zat besi', 'mg', 1], ['natrium_mg', /natrium|sodium/, 'natrium', 'mg', 0]
  ];

  // ---------- alat bantu
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function clean(s) { return String(s == null ? '' : s).toLowerCase().replace(/½/g, ' 1/2').replace(/¼/g, ' 1/4').replace(/¾/g, ' 3/4').normalize('NFKD').replace(/[^\x00-\x7f]/g, ''); }
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  function num(v, d) { return Number(v).toLocaleString('id-ID', { maximumFractionDigits: d == null ? 0 : d }); }
  function joinList(a) { return a.length < 2 ? (a[0] || '') : a.length === 2 ? a.join(' dan ') : a.slice(0, -1).join(', ') + ', dan ' + a[a.length - 1]; }
  function cut(s, n) { s = String(s).trim(); return s.length <= n ? s : s.slice(0, n).replace(/\s+\S*$/, '') + '…'; }
  function lcsRatio(a, b) {
    var prev = new Array(b.length + 1).fill(0), cur = new Array(b.length + 1).fill(0);
    for (var i = 1; i <= a.length; i++) {
      for (var j = 1; j <= b.length; j++) cur[j] = a[i - 1] === b[j - 1] ? prev[j - 1] + 1 : Math.max(prev[j], cur[j - 1]);
      var t = prev; prev = cur; cur = t;
    }
    return (a.length + b.length) ? 200 * prev[b.length] / (a.length + b.length) : 100;
  }
  function closest(word, list, min) {
    var best = null, bs = min;
    list.forEach(function (w) {
      if (Math.abs(w.length - word.length) > 2 || w[0] !== word[0]) return;
      var r = lcsRatio(word, w); if (r > bs || (r === bs && !best)) { bs = r; best = w; }
    });
    return best;
  }

  // Ciri TF-IDF: kata utuh, pasangan kata, dan potongan 3-4 huruf (tahan imbuhan & typo).
  function features(text) {
    var w = text.split(' ').filter(Boolean), f = {};
    var add = function (k, v) { f[k] = (f[k] || 0) + v; };
    w.forEach(function (x, i) {
      add('w:' + x, 1.4);
      if (i) add('b:' + w[i - 1] + ' ' + x, 0.7);
      var p = ' ' + x + ' ';
      for (var n = 3; n <= 4; n++) for (var j = 0; j + n <= p.length; j++) add('g:' + p.substr(j, n), 0.35);
    });
    return f;
  }

  function create(opt) {
    var normIng = function (s) { return opt.normalizeIngredient(s); };
    var SUBS = opt.substitutions || {}, slang = opt.slang || {};
    var slangRe = new RegExp('\\b(?:' + Object.keys(slang).sort(function (a, b) { return b.length - a.length; }).map(esc).join('|') + ')\\b', 'g');
    var terms = new Set((opt.terms || []).concat(Object.keys(SUBS), Object.keys(ALLERGY_WORDS), ['garam', 'gula', 'minyak', 'minyak goreng', 'merica', 'lada', 'penyedap', 'kaldu bubuk', 'micin']));

    // ---------- latih pengenal maksud
    var docs = [];
    Object.keys(INTENTS).forEach(function (k) { INTENTS[k].forEach(function (q) { docs.push({ intent: k, f: features(prepare(q)) }); }); });
    var df = {};
    docs.forEach(function (d) { Object.keys(d.f).forEach(function (t) { df[t] = (df[t] || 0) + 1; }); });
    var idf = function (t) { return Math.log((1 + docs.length) / (1 + (df[t] || 0))) + 1; };
    function vector(f) {
      var v = {}, n = 0, t;
      for (t in f) { v[t] = f[t] * idf(t); n += v[t] * v[t]; }
      n = Math.sqrt(n) || 1;
      for (t in v) v[t] /= n;
      return v;
    }
    docs.forEach(function (d) { d.v = vector(d.f); });
    var keywords = [];
    Object.keys(INTENTS).forEach(function (k) { INTENTS[k].forEach(function (q) { q.split(' ').forEach(function (w) { if (w.length >= 4 && keywords.indexOf(w) < 0) keywords.push(w); }); }); });
    var keySet = new Set(keywords);

    function prepare(q) { return q.split(' ').filter(function (w) { return w && !FILLER.has(w); }).join(' '); }
    function classify(text) {
      var v = vector(features(text)), best = {};
      docs.forEach(function (d) {
        var s = 0, t; for (t in v) if (d.v[t]) s += v[t] * d.v[t];
        if (!(d.intent in best) || s > best[d.intent]) best[d.intent] = s;
      });
      return Object.keys(best).map(function (k) { return { intent: k, score: best[k] }; }).sort(function (a, b) { return b.score - a.score; });
    }

    function toStandard(s) { return clean(s).replace(slangRe, function (k) { return slang[k]; }); }

    // Bahan resep: baris mentah + nama baku + kelompok ("Bumbu halus:").
    function ingredientRows(ctx) {
      var head = '', rows = [];
      (ctx.ingredients || []).forEach(function (raw) {
        var t = String(raw).trim();
        if (!t) return;
        if (/:$/.test(t)) { head = t.replace(/:+$/, ''); return; }
        var names = t.replace(/\([^)]*\)/g, ' ').split(/(?:,(?!\d)|[;&+]|\bdan\b)/).map(normIng).filter(Boolean);
        var whole = normIng(t); if (whole && names.indexOf(whole) < 0) names.push(whole);
        rows.push({ raw: t, names: names, std: toStandard(t), group: head });
      });
      return rows;
    }
    function covers(a, b) { return a === b || a.indexOf(b + ' ') === 0 || b.indexOf(a + ' ') === 0; }
    function rowsFor(rows, ing) {
      var hit = rows.filter(function (r) { return r.names.some(function (n) { return covers(n, ing); }); });
      if (!hit.length) { var re = new RegExp('\\b' + esc(ing) + '\\b'); hit = rows.filter(function (r) { return re.test(r.std); }); }
      return hit;
    }

    // Cari bahan di pertanyaan, dari frasa 3 kata sampai 1 kata.
    function findIngredients(words, rows) {
      var known = new Set(terms);
      rows.forEach(function (r) { r.names.forEach(function (n) { known.add(n); if (n.split(' ')[0].length > 3) known.add(n.split(' ')[0]); }); });
      var recipeNames = [];
      rows.forEach(function (r) { r.names.forEach(function (n) { if (n.length >= 5 && n.indexOf(' ') < 0) recipeNames.push(n); }); });
      var out = [], found = [], i = 0;
      while (i < words.length) {
        var hit = null, len = 0;
        for (var n = Math.min(3, words.length - i); n >= 1 && !hit; n--) {
          var part = words.slice(i, i + n), exact = part.join(' ').replace(/(nya|ku|mu)$/, '');
          if (n > 1 && (known.has(exact) || known.has(normIng(exact)) && normIng(exact).split(' ').length >= n)) { hit = known.has(exact) ? exact : normIng(exact); len = n; break; }
          if (part.some(function (w) { return /\d/.test(w); }) || (n === 1 && (keySet.has(part[0]) && !terms.has(part[0]) || FILLER.has(part[0])))) continue;
          if (n > 1 && (keySet.has(part[0]) && !terms.has(part[0]) || keySet.has(part[n - 1]) && !terms.has(part[n - 1]) || FILLER.has(part[0]) || FILLER.has(part[n - 1]))) continue;
          var phrase = part.join(' '), bare = part.slice(0, -1).concat(part[n - 1].replace(/(nya|ku|mu)$/, '')).join(' ');
          [phrase, bare].some(function (p) {
            if (p.length < 3) return false;
            if (known.has(p)) { hit = p; return true; }
            var std = normIng(p);
            if (std && known.has(std) && std.split(' ').length >= p.split(' ').length) { hit = std; return true; }
            return false;
          });
          if (!hit && n === 1 && bare.length >= 5) hit = closest(bare, recipeNames.concat(Object.keys(SUBS)), 85);
          if (hit) len = n;
        }
        if (hit) { out.push('bahanx'); if (found.indexOf(hit) < 0) found.push(hit); i += len; } else { out.push(words[i]); i++; }
      }
      return { words: out, found: found };
    }

    function understand(q, ctx, rows) {
      var text = clean(q).replace(/(\d+)\s*x\b/g, '$1 kali').replace(/([a-z])2\b/g, '$1').replace(/[^a-z0-9/.,\s]/g, ' ').replace(/[.,/](?!\d)/g, ' ');
      var words = text.split(/\s+/).filter(Boolean);
      var flat = [];
      words.forEach(function (w) { (function () { var has = Object.prototype.hasOwnProperty, b = w.replace(/nya$/, ''); return has.call(CHAT_SLANG, w) ? CHAT_SLANG[w] : has.call(CHAT_SLANG, b) ? CHAT_SLANG[b] : w; })().split(' ').forEach(function (x) { flat.push(x); }); });
      var joined = ' ' + flat.join(' ') + ' ', number = null, term = null, tool = null;

      // "gimana tahu sudah matang": tahu = mengetahui, bukan bahan
      var know = KNOW_RE.test(joined) && /\b(matang|mentah|sudah|jadi|belum|basi)\b/.test(joined);
      if (know) joined = joined.replace(KNOW_RE, function (m) { return m.replace('tahu', 'mengetahui'); });

      Object.keys(TOOLS).concat(Object.keys(TOOL_ALIAS)).some(function (t) {
        var re = new RegExp(' ' + t + '(nya|ku)? ');
        if (re.test(joined)) { tool = TOOL_ALIAS[t] || t; joined = joined.replace(re, ' alatx '); return true; }
        return false;
      });
      if (/\b(apa itu|itu apa|itu apaan|maksud|maksudnya|arti|artinya|apa artinya|apa sih|bedanya|cara)\b|\bitu (ngapain|diapakan|bagaimana)\b|\bapi (kecil|sedang)\b.*\b(bagaimana|apa)\b/.test(joined)) Object.keys(TERMS).concat(Object.keys(TERM_ALIAS)).some(function (t) {
        var re = new RegExp(' ' + t + '(nya)? ');
        if (re.test(joined)) { term = TERM_ALIAS[t] || t; joined = joined.replace(re, ' istilahx '); return true; }
        return false;
      });

      // Angka: "4 orang", "empat porsi", "langkah 3"
      var m = /\b(\d+(?:[.,]\d+)?)\b/.exec(joined);
      if (m) { number = parseFloat(m[1].replace(',', '.')); joined = joined.replace(m[0], 'angkax'); }
      else {
        m = /\b(satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan|sepuluh)\b(?= (orang|porsi|kali)\b)/.exec(joined) || /langkah (?:ke )?(satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan|sepuluh)\b/.exec(joined);
        if (m) { number = NUMBERS[m[1]]; joined = joined.replace(m[1], 'angkax'); }
      }

      var ing = findIngredients(joined.trim().split(/\s+/), rows);
      var fixed = ing.words.map(function (w) {
        if (w.length < 4 || keySet.has(w) || /x$/.test(w)) return w;
        var stem = w.replace(/(nya|ku|mu)$/, '');
        if (keySet.has(stem)) return stem;
        return closest(w, keywords, TYPO_RATIO) || w;
      });
      return { text: prepare(fixed.join(' ')), plain: joined.trim(), fixed: fixed.join(' '), ings: ing.found, number: number, term: term, tool: tool, know: know };
    }

    // ---------- jawaban per maksud
    var need = { ganti: 'Bahan apa yang mau diganti? Contoh: "santan bisa diganti apa?"', takaran: 'Takaran bahan yang mana? Contoh: "kecapnya berapa?"', kapan: 'Bahan yang mana? Contoh: "kapan masukkan bawang?"', ada_bahan: 'Bahan apa yang mau dicek? Contoh: "ada udangnya nggak?"' };

    function subsFor(ing) {
      if (SUBS[ing]) return SUBS[ing];
      var best = null;
      Object.keys(SUBS).forEach(function (k) { if (ing.indexOf(k + ' ') === 0 && (!best || k.length > best.length)) best = k; });
      return best ? SUBS[best] : null;
    }
    function stepText(ctx, i) { return 'Langkah ' + (i + 1) + ' dari ' + ctx.steps.length + ': ' + cut(ctx.steps[i], 420); }
    function sentenceWith(text, re) {
      var parts = String(text).split(/(?<=[.!?])\s+|\n/), i;
      for (i = 0; i < parts.length; i++) if (re.test(toStandard(parts[i]))) return cut(parts[i], 240);
      return cut(text, 240);
    }
    function ingRe(ing) { return new RegExp('\\b' + esc(ing) + '\\b'); }

    function durations(text) {
      var out = [], m, re = /((?:±|\+-|kurang lebih|sekitar|kira-kira)?\s*\d+(?:[.,/]\d+)?(?:\s*(?:-|–|sampai|sd|s\/d)\s*\d+)?\s*(?:menit|mnt|jam|detik)|(?:setengah|satu|dua|seperempat) jam|semalaman|sejam)/gi;
      while ((m = re.exec(text))) out.push(m[1].trim());
      return out;
    }

    function scaleLine(line, factor) {
      if (/^\s*(secukupnya|sejumput|sesuai selera)/i.test(line)) return line;
      var depth = 0;
      return line.replace(/½/g, '1/2').replace(/¼/g, '1/4').replace(/¾/g, '3/4').replace(/\(|\)|(\d+\s+\d+\/\d+|\d+\/\d+|\d+(?:[.,]\d+)?)/g, function (m, n, pos, all) {
        if (m === '(') { depth++; return m; }
        if (m === ')') { depth--; return m; }
        if (depth > 0) return m;
        var before = all.slice(0, pos), after = all.slice(pos + m.length);
        if (/(potong|bagi|belah|iris|jadi|menjadi|no|nomor|uk|ukuran|x)\.?\s*$/i.test(before) || /^\s*(bagian|cm|mm|%)/i.test(after) || /[a-z]$/i.test(before)) return m;
        var v = 0;
        n.split(/\s+/).forEach(function (p) { var f = p.split('/'); v += f.length === 2 ? f[0] / f[1] : parseFloat(p.replace(',', '.')); });
        if (!isFinite(v) || v <= 0 || (v >= 1000 && !/^\s*(g|gr|gram|ml|cc)\b/i.test(after))) return m; // "tempe 3000" = harga
        return num(v * factor, 2 > v * factor ? 2 : 1);
      });
    }

    function nutritionLine(n) {
      var p = function (k, d) { return num(n.total[k] / n.servings, d); };
      return 'sekitar ' + p('energi_kkal', 0) + ' kkal, ' + p('protein_g', 1) + ' g protein, ' + p('lemak_g', 1) + ' g lemak, dan ' + p('karbohidrat_g', 1) + ' g karbohidrat';
    }

    var H = {
      ganti: function (u, ctx) {
        var ing = u.ings[0];
        if (!ing) return need.ganti;
        var s = subsFor(ing);
        // "bisa pakai margarin sebagai ganti mentega?": cek pasangan yang disebut
        if (u.ings.length > 1) {
          for (var i = 0; i < 2; i++) {
            var a = u.ings[i], b = u.ings[1 - i], sa = subsFor(a);
            if (sa && sa.some(function (x) { return x.indexOf(b) >= 0; })) return 'Bisa. ' + cap(b) + ' termasuk pengganti ' + a + ' yang disarankan. Masukkan sedikit demi sedikit, lalu cicipi.';
          }
          if (s) return 'Aku belum punya catatan soal ' + joinList(u.ings.slice(0, 2)) + '. Yang aku tahu, ' + ing + ' bisa diganti ' + s.join(' atau ') + '.';
        }
        if (!s) return rowsFor(ctx.rows, ing).length
          ? 'Aku belum punya catatan pengganti untuk ' + ing + '. Kalau cuma bumbu pelengkap, biasanya bisa dilewati, tapi rasanya akan sedikit berbeda.'
          : cap(ing) + ' tidak ada di daftar bahan resep ini, dan aku belum punya catatan penggantinya.';
        return cap(ing) + ' bisa diganti ' + s.join(' atau ') + '.' + (s.length > 1 ? ' Yang disebut pertama paling disarankan.' : '') + ' Rasanya bisa sedikit berbeda, jadi cicipi dulu sebelum disajikan.';
      },
      kurang: function (u, ctx) {
        if (!(ctx.owned || []).length) return 'Aku belum tahu bahan yang kamu punya, karena resep ini dibuka tanpa daftar bahanmu. Bahan utamanya: ' + joinList((ctx.missing || []).slice(0, 12)) + '.';
        if (!ctx.missing.length) return 'Bahan utamamu sudah lengkap. Cek juga bumbu dasar seperti garam, gula, dan minyak, ya.';
        var tips = ctx.missing.map(function (m) { var s = subsFor(m); return s ? m + ' (bisa diganti ' + s[0] + ')' : m; });
        return 'Yang belum kamu punya: ' + joinList(tips) + '. Bumbu dasar seperti garam, gula, dan minyak tidak aku hitung.';
      },
      daftar_bahan: function (u, ctx) {
        var rows = ctx.rows;
        if (/bumbu/.test(u.fixed)) { var b = rows.filter(function (r) { return /bumbu|halus/i.test(r.group); }); if (b.length) rows = b; }
        return (rows === ctx.rows ? 'Bahan resep ini:' : 'Bumbunya:') + rows.slice(0, 25).map(function (r) { return '\n• ' + r.raw; }).join('');
      },
      takaran: function (u, ctx) {
        if (!u.ings.length) return need.takaran;
        return u.ings.slice(0, 3).map(function (ing) {
          var r = rowsFor(ctx.rows, ing);
          if (!r.length) return cap(ing) + ' tidak ada di daftar bahan resep ini.';
          return 'Untuk ' + ing + ', resepnya menulis: ' + joinList(r.slice(0, 4).map(function (x) { return '"' + x.raw + '"' + (x.group ? ' (' + x.group.toLowerCase() + ')' : ''); })) + '.' +
            (r.every(function (x) { return !/\d|½|¼|¾/.test(x.raw); }) ? ' Takarannya tidak ditulis pasti, jadi mulai dari sedikit lalu cicipi.' : '');
        }).join(' ');
      },
      ada_bahan: function (u, ctx) {
        if (!u.ings.length) return need.ada_bahan;
        if (u.ings.length === 1 && u.ings[0] in ALLERGY_WORDS) return allergyAnswer(ALLERGY_WORDS[u.ings[0]], ctx, u.ings[0]);
        return u.ings.slice(0, 3).map(function (ing) {
          var r = rowsFor(ctx.rows, ing);
          return r.length ? 'Ada. Di daftar bahan tertulis "' + r[0].raw + '".' : 'Aku tidak menemukan ' + ing + ' di daftar bahan resep ini.';
        }).join(' ');
      },
      alergi: function (u, ctx) {
        if (/halal/.test(u.plain)) return 'Aku tidak bisa memastikan kehalalan. Cek label halal di bahan kemasan seperti kecap, saus, kaldu, dan daging olahan.';
        var all = ctx.rows.map(function (r) { return r.std; }).join(' | ');
        if (/vegetarian|vegan|nabati/.test(u.plain)) {
          var vegan = /vegan|nabati/.test(u.plain), m = MEAT.exec(all), n = vegan ? ANIMAL.exec(all) : null;
          if (m || n) return 'Tidak cocok, karena di daftar bahannya ada ' + (m || n)[0] + '.';
          return 'Aku tidak menemukan daging, ikan, atau makanan laut' + (vegan ? ', telur, dan susu' : '') + ' di daftar bahannya. Tetap cek label bumbu kemasan, karena ada yang mengandung kaldu hewani.';
        }
        for (var i = 0; i < u.ings.length; i++) {
          var w = u.ings[i].split(' ').filter(function (x) { return x in ALLERGY_WORDS; })[0];
          if (w) return allergyAnswer(ALLERGY_WORDS[w], ctx, w);
          var r = rowsFor(ctx.rows, u.ings[i]);
          return r.length ? 'Hati-hati, resep ini memakai ' + u.ings[i] + ': "' + r[0].raw + '". Sebaiknya pilih resep lain kalau kamu alergi.'
            : 'Aku tidak menemukan ' + u.ings[i] + ' di daftar bahannya. Tetap baca label bahan kemasan, karena resep bisa saja tidak lengkap.';
        }
        var found = ALLERGENS.filter(function (a) { return a[1].test(all); }).map(function (a) { return a[0]; });
        return (found.length ? 'Pemicu alergi umum yang aku temukan di daftar bahannya: ' + joinList(found) + '.' : 'Aku tidak menemukan pemicu alergi umum di daftar bahannya.') +
          ' Daftar ini dibaca dari teks resep dan bisa tidak lengkap, jadi tetap cek label kemasan.';
      },
      gizi: function (u, ctx) {
        var n = ctx.nutrition;
        if (!n || !n.total) return 'Data gizi resep ini belum tersedia.';
        var asked = NUTRIENTS.filter(function (x) { return x[1].test(u.fixed); });
        var low = n.confidence === 'rendah' ? ' Keyakinannya rendah karena banyak takaran yang tidak jelas.' : '';
        if (u.ings.length && asked.some(function (x) { return x[0] === 'energi_kkal'; }) && n.items) {
          var it = n.items.filter(function (x) { return covers(x.name, u.ings[0]); })[0];
          if (it && it.tkpi) return cap(it.name) + ' menyumbang sekitar ' + num(it.kcal) + ' kkal untuk seluruh resep (perkiraan berat ' + num(it.grams) + ' g). Datanya dari TKPI.';
        }
        if (asked.length === 1 || asked.length && asked.length < 4) return 'Per porsi ada ' + joinList(asked.map(function (x) { return 'sekitar ' + num(n.total[x[0]] / n.servings, x[4]) + ' ' + x[3] + (x[0] === 'energi_kkal' ? '' : ' ' + x[2]); })) +
          ', dengan asumsi resep ini jadi ' + n.servings + ' porsi. Ini perkiraan dari data TKPI, bukan angka pasti.' + low;
        return 'Per porsi ' + nutritionLine(n) + ', dengan asumsi resep ini jadi ' + n.servings + ' porsi. Ini perkiraan dari data TKPI, bukan angka pasti.' + low;
      },
      medis: function (u, ctx) {
        return 'Aku tidak bisa memberi saran medis atau diet. ' + (ctx.nutrition && ctx.nutrition.total ? 'Sebagai gambaran, per porsinya ' + nutritionLine(ctx.nutrition) + '. Angka ini perkiraan. ' : '') + 'Kalau ada kondisi kesehatan khusus, tanyakan ke dokter atau ahli gizi, ya.';
      },
      langkah_kini: function (u, ctx) { return stepText(ctx, ctx.step); },
      langkah_lanjut: function (u, ctx) { return ctx.step + 1 < ctx.steps.length ? stepText(ctx, ctx.step + 1) : 'Ini sudah langkah terakhir. Setelah selesai, cicipi dulu, lalu sajikan selagi hangat.'; },
      langkah_lalu: function (u, ctx) { return ctx.step > 0 ? stepText(ctx, ctx.step - 1) : 'Kamu masih di langkah pertama, jadi belum ada langkah sebelumnya.'; },
      langkah_nomor: function (u, ctx) {
        if (u.number == null) return H.langkah_kini(u, ctx);
        return u.number >= 1 && u.number <= ctx.steps.length && u.number % 1 === 0 ? stepText(ctx, u.number - 1) : 'Resep ini cuma punya ' + ctx.steps.length + ' langkah.';
      },
      langkah_semua: function (u, ctx) {
        if (/pertama|mulai/.test(u.fixed)) return stepText(ctx, 0);
        return 'Ada ' + ctx.steps.length + ' langkah, dan kamu di langkah ' + (ctx.step + 1) + ':' + ctx.steps.map(function (s, i) { return '\n' + (i + 1) + '. ' + cut(s, 110); }).join('');
      },
      kapan: function (u, ctx) {
        var ing = u.ings[0];
        if (!ing) return need.kapan;
        var re = ingRe(ing), at = [], rows = rowsFor(ctx.rows, ing);
        ctx.steps.forEach(function (s, i) { if (re.test(toStandard(s))) at.push(i); });
        var prep = rows.length && /potong|iris|olah|cincang|apakan/.test(u.plain) && /potong|iris|cincang|halus|geprek|memar|parut|suwir|rebus|goreng/i.test(rows[0].raw) ? 'Di daftar bahan tertulis "' + rows[0].raw + '". ' : '';
        if (at.length) return prep + cap(ing) + ' disebut di langkah ' + joinList(at.slice(0, 5).map(function (i) { return String(i + 1); })) + '. Di langkah ' + (at[0] + 1) + ' tertulis: "' + sentenceWith(ctx.steps[at[0]], re) + '"';
        if (rows.length && rows[0].group) {
          var g = /halus/i.test(rows[0].group) ? /\b(halus|bumbu)\b/ : new RegExp('\\b' + esc(toStandard(rows[0].group).trim().split(/\s+/)[0]) + '\\b');
          for (var i = 0; i < ctx.steps.length; i++) if (g.test(toStandard(ctx.steps[i]))) return cap(ing) + ' termasuk kelompok "' + rows[0].group + '", yang disebut di langkah ' + (i + 1) + ': "' + sentenceWith(ctx.steps[i], g) + '"';
        }
        return rows.length ? 'Langkahnya tidak menyebut ' + ing + ' secara khusus, padahal ada di daftar bahan. Kemungkinan masuk bersama bumbu atau bahan lain.' : cap(ing) + ' tidak ada di resep ini.';
      },
      waktu: function (u, ctx) {
        var verb = /\b(?:di)?(rebus|goreng|kukus|tumis|ungkep|panggang|bakar|marinasi|diam|rendam)/.exec(u.plain), all = [];
        ctx.steps.forEach(function (s, i) { durations(s).forEach(function (d) { all.push({ i: i, d: d, s: toStandard(s) }); }); });
        var pick = all;
        if (verb) pick = all.filter(function (x) { return x.s.indexOf(verb[1]) >= 0; });
        if (u.ings.length) { var p2 = pick.filter(function (x) { return ingRe(u.ings[0]).test(x.s); }); if (p2.length) pick = p2; }
        if (pick.length) return 'Waktu yang ditulis di resep: ' + joinList(pick.slice(0, 6).map(function (x) { return x.d + ' (langkah ' + (x.i + 1) + ')'; })) + '. Besar api tiap kompor beda, jadi tetap cek kematangannya.';
        return 'Resep ini tidak menulis waktu' + (verb ? ' untuk bagian itu' : ' memasaknya') + (all.length ? '. Yang tertulis hanya ' + joinList(all.slice(0, 4).map(function (x) { return x.d + ' (langkah ' + (x.i + 1) + ')'; })) : '') + '. Patokannya: ' + doneness(u, ctx);
      },
      porsi: function (u, ctx) {
        var base = (ctx.nutrition && ctx.nutrition.servings) || null, factor = null, label = '';
        if (/setengah/.test(u.plain)) { factor = 0.5; label = 'setengah resep'; }
        else if (/\bkali\b/.test(u.plain) && (u.number || /dua/.test(u.plain))) { factor = u.number || 2; label = num(factor, 1) + ' kali resep'; }
        else if (u.number && base) { factor = u.number / base; label = num(u.number, 1) + ' porsi'; }
        else if (/sendiri/.test(u.plain) && base) { factor = 1 / base; label = '1 porsi'; }
        if (!factor) return base ? 'Resep ini diperkirakan jadi ' + base + ' porsi, dihitung dari berat bahannya karena resep aslinya tidak menulis porsi. Mau diubah? Tulis misalnya "kalau untuk 4 orang?"' : 'Jumlah porsi resep ini belum diketahui.';
        if (factor > 20 || factor <= 0) return 'Jumlahnya terlalu jauh dari resep aslinya, jadi hitunganku tidak bisa diandalkan.';
        var rows = u.ings.length ? rowsFor(ctx.rows, u.ings[0]) : ctx.rows;
        if (!rows.length) rows = ctx.rows;
        return 'Perkiraan bahan untuk ' + label + (/porsi/.test(label) ? ' (resep asli dianggap ' + base + ' porsi)' : '') + ':' + rows.slice(0, 25).map(function (r) { return '\n• ' + scaleLine(r.raw, factor); }).join('') +
          '\nBumbu dan garam sebaiknya ditambah bertahap sambil dicicipi.';
      },
      matang: function (u, ctx) {
        var raw = /\b(mentah|berdarah|merah|bening|setengah matang)\b/.test(u.plain);
        return (raw ? 'Jangan dimakan dulu kalau bagian dalamnya masih mentah, masak lagi sampai matang. ' : '') + doneness(u, ctx);
      },
      simpan: function (u, ctx) {
        if (/luar kulkas|suhu ruang|semalaman|didiamkan|ditinggal/.test(u.plain)) return 'Sebaiknya jangan dimakan kalau sudah lebih dari 2 jam di suhu ruang, apalagi semalaman. Dipanaskan lagi pun belum tentu membuatnya aman. Lain kali, masukkan ke kulkas paling lama 2 jam setelah matang.';
        var coco = ctx.rows.some(function (r) { return /santan/.test(r.std); });
        return 'Masukkan ke wadah tertutup dan simpan di kulkas paling lama 2 jam setelah matang. Umumnya tahan 3–4 hari di kulkas. Hangatkan sampai benar-benar panas (74°C) sebelum dimakan, dan buang kalau bau, berlendir, atau berubah warna.' +
          (coco ? ' Resep ini memakai santan yang lebih cepat basi, jadi habiskan lebih awal.' : '');
      },
      masalah: function (u) {
        var t = u.plain + ' ' + u.fixed;
        for (var i = 0; i < PROBLEMS.length; i++) if (PROBLEMS[i][0].test(t)) return PROBLEMS[i][1];
        return 'Masalahnya apa? Aku bisa bantu kalau masakannya terlalu asin, pedas, manis, hambar, encer, gosong, amis, lengket, atau alot.';
      },
      istilah: function (u) { return u.term ? TERMS[u.term] : 'Istilah itu belum ada di catatanku. Yang aku tahu antara lain sangrai, ungkep, marinasi, memarkan, dan blansir.'; },
      alat: function (u, ctx) {
        if (u.tool) return TOOLS[u.tool];
        var t = toStandard(ctx.steps.join(' ')), f = Object.keys(TOOLS).filter(function (x) { return new RegExp('\\b' + x + '\\b').test(t); });
        return f.length ? 'Alat yang disebut di langkahnya: ' + joinList(f) + '. Siapkan juga pisau dan talenan.' : 'Resepnya tidak menyebut alat khusus. Biasanya cukup wajan, spatula, pisau, dan talenan.';
      },
      sapaan: function (u, ctx) { return 'Halo! Aku siap bantu kamu masak ' + ctx.title + '. Kamu bisa tanya bahan pengganti, takaran, langkah, atau gizinya.'; },
      terima_kasih: function () { return 'Sama-sama, selamat masak!'; },
      bantuan: function () { return 'Aku bisa bantu soal resep ini: bahan pengganti, bahan yang kurang, takaran, ubah porsi, langkah, waktu, tanda matang, alergi, gizi, cara menyimpan, dan masakan yang keasinan atau gosong. Jawabanku diambil dari data resep, bukan dari internet.'; }
    };

    function allergyAnswer(idx, ctx, word) {
      var a = ALLERGENS[idx], hits = ctx.rows.filter(function (r) { return a[1].test(r.std); });
      if (hits.length) return 'Hati-hati. Resep ini memakai bahan kelompok ' + a[0] + ': ' + joinList(hits.slice(0, 4).map(function (r) { return '"' + r.raw + '"'; })) + '. Kalau kamu alergi, sebaiknya pilih resep lain.';
      for (var i = 0; i < ctx.steps.length; i++) if (a[1].test(toStandard(ctx.steps[i]))) return 'Hati-hati. Di daftar bahan tidak tertulis, tapi langkah ' + (i + 1) + ' menyebut bahan kelompok ' + a[0] + '. Kalau kamu alergi, sebaiknya pilih resep lain.';
      return 'Aku tidak menemukan ' + word + ' di daftar bahan maupun langkahnya. Tetap baca label bahan kemasan, karena resep bisa saja tidak lengkap.';
    }
    function doneness(u, ctx) {
      var pick = function (t) { for (var i = 0; i < PROTEIN.length; i++) if (PROTEIN[i][1].test(t)) return PROTEIN[i][0]; return null; };
      var p = pick(u.ings.join(' '));
      if (!p) p = pick(toStandard(ctx.title)) || (ctx.categories || [])[0] || pick(ctx.rows.map(function (r) { return r.std; }).join(' '));
      return DONENESS[p] || 'Pastikan bahan sudah panas sampai ke dalam. Untuk daging, ayam, dan makanan laut, jangan dimakan selagi masih mentah di tengahnya.';
    }

    var EXAMPLES = 'Coba tanya, misalnya: "santan bisa diganti apa?", "habis ini ngapain?", atau "berapa kalorinya?"';

    function answer(question, context, memory) {
      var ctx = Object.assign({ title: 'resep ini', ingredients: [], steps: [], step: 0, owned: [], missing: [], categories: [] }, context);
      ctx.steps = ctx.steps.length ? ctx.steps : ['Langkah belum tersedia.'];
      ctx.step = Math.max(0, Math.min(ctx.steps.length - 1, ctx.step || 0));
      ctx.rows = ingredientRows(ctx);
      var u = understand(question, ctx, ctx.rows), rank = classify(u.text), top = rank[0];
      var intent = top.score >= MIN_SCORE ? top.intent : null;
      var prev = memory && memory.intent;

      // Aturan kecil untuk kata yang maksudnya sudah pasti.
      if (/\b(alergi|alergen|halal|vegan|vegetarian)\b/.test(u.plain)) intent = 'alergi';
      else if (/\b(diabetes|kolesterol|hamil|menyusui|darah tinggi|hipertensi|asam urat|maag|jantung|ginjal|bayi|balita|diet|berat badan)(nya)?\b/.test(u.plain)) intent = 'medis';
      // Soal keamanan pangan didahulukan: daging merah muda / mentah tidak boleh dijawab hal lain.
      else if (/\b(mentah|berdarah|merah muda|setengah matang)\b/.test(u.plain) || /\bmasih (merah|bening)\b/.test(u.plain)) intent = 'matang';
      else if (/\b(luar kulkas|suhu ruang|semalaman|didiamkan|ditinggal)\b/.test(u.plain) && !/marinasi|rendam/.test(u.plain)) intent = 'simpan';
      else if (/\bjam berapa\b/.test(u.plain)) intent = null;
      else if (/\b(freezer|kulkas|basi)\b/.test(u.plain) && intent !== 'alat') intent = 'simpan';
      else if (intent === 'takaran' && /\b(waktu|lama|menit)\b/.test(u.plain)) intent = 'waktu';
      else if (/\b(lengket|gosong|hangus|alot|amis|hambar|hancur)\b/.test(u.plain)) intent = 'masalah';
      else if (/\btidak renyah\b|\bkebanyakan\b|\bterlalu banyak\b|\bterlalu (asin|pedas|manis|asam|encer|kental|berminyak)\b/.test(u.plain)) intent = 'masalah';
      else if (intent === 'waktu' && /\bporsi\b/.test(u.plain)) intent = 'porsi';
      else if (intent === 'ada_bahan' && /^(gluten|gandum|seafood|laktosa)$/.test(u.ings[0] || '')) intent = 'alergi';
      else if (u.term && !u.ings.length) intent = 'istilah';
      else if (/\b(kalori|protein|lemak|karbohidrat|kalsium|natrium|zat besi|gizi|nutrisi)(nya)?\b/.test(u.plain) && intent !== 'porsi') intent = 'gizi';
      else if (u.tool && intent !== 'kapan' && intent !== 'waktu') intent = 'alat';
      else if (/\blangkah (ke )?angkax\b/.test(u.plain)) intent = 'langkah_nomor';
      else if (intent === 'langkah_nomor' && u.number == null) intent = 'langkah_kini';
      // Pertanyaan lanjutan: "kalau telur?", "terus kecapnya?" memakai maksud sebelumnya.
      var carry = { ganti: 1, takaran: 1, kapan: 1, ada_bahan: 1, alergi: 1, matang: 1 };
      if (prev && carry[prev] && u.ings.length && (/^(kalau |terus |lalu |sama |juga )?bahanx( bagaimana| juga)?$/.test(u.text) || !intent && u.text.split(' ').length <= 3)) intent = prev;
      // "kalau itu nggak ada juga?" setelah menanyakan pengganti
      if (prev === 'ganti' && !u.ings.length && memory.ings && /\btidak (ada|punya) juga\b|\bjuga tidak (ada|punya)\b|\bselain itu\b|\byang lain\b/.test(u.plain))
        return { text: 'Untuk ' + memory.ings[0] + ', catatanku cuma itu. Kalau bukan bahan utama, kamu bisa melewatinya dan menyesuaikan bumbunya sambil dicicipi.', intent: 'ganti', score: 1, memory: memory, understood: u };

      if (!intent && u.ings.length) return { text: 'Maksudmu soal ' + u.ings[0] + ' yang mana? Aku bisa jawab misalnya "' + u.ings[0] + ' bisa diganti apa?", "' + u.ings[0] + ' berapa banyak?", atau "kapan masukkan ' + u.ings[0] + '?"', intent: null, score: top.score, memory: memory || null, understood: u };
      if (!intent) return { text: 'Maaf, aku belum bisa menjawab itu. Aku cuma bisa bantu soal resep yang sedang dibuka. ' + EXAMPLES, intent: null, score: top.score, memory: memory || null, understood: u };
      // Pertanyaan tanpa nama bahan memakai bahan yang dibahas sebelumnya: "itu berapa banyak?"
      if (!u.ings.length && memory && memory.ings && memory.ings.length && /\b(itu|tadi|tersebut)\b/.test(u.plain) && (intent === 'takaran' || intent === 'kapan' || intent === 'ganti')) u.ings = memory.ings.slice();
      return { text: H[intent](u, ctx), intent: intent, score: top.score, memory: { intent: intent, ings: u.ings.length ? u.ings : (memory && memory.ings) || [] }, understood: u };
    }

    // Tombol contoh pertanyaan, disesuaikan dengan resep yang dibuka.
    function suggestions(ctx) {
      var out = ['Habis ini ngapain?'];
      if ((ctx.owned || []).length && (ctx.missing || []).length) out.push('Aku kurang bahan apa?');
      var names = (ctx.missing || []).concat(ctx.main || []), swap = names.filter(subsFor)[0];
      if (swap) out.push(cap(swap) + ' bisa diganti apa?');
      out.push('Berapa kalori per porsinya?', 'Gimana tahu sudah matang?', 'Ada pemicu alergi nggak?', 'Kalau untuk 4 orang?');
      return out;
    }

    return { answer: answer, suggestions: suggestions, intents: Object.keys(INTENTS) };
  }

  return { create: create };
});
