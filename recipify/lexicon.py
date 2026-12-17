"""Kamus untuk normalisasi bahan: satuan, stopwords, sinonim/slang, dan pantry staples.

Semua kamus dikumpulkan di file ini agar mudah dicek dan ditambah.
"""

from __future__ import annotations

# Frasa satuan / takaran multi-kata (dihapus sebelum tokenisasi).
UNIT_PHRASES: list[str] = [
    "sendok makan", "sendok teh", "sendok sayur", "sesuai selera", "sesuai rasa",
    "secukup nya", "secukupnya", "kurang lebih", "kira kira", "ukuran sedang",
    "ukuran besar", "ukuran kecil",
]

# Satuan / takaran satu kata.
UNITS: set[str] = {
    "siung", "siuang", "sdm", "sdt", "sdmk", "sdtk", "sendok", "sachet", "saset", "sct",
    "bungkus", "bks", "bgks", "bngks", "pak", "pack", "buah", "bh", "gr", "grm", "gram",
    "kg", "kilo", "ons", "ml", "liter", "ltr", "lt", "cc", "lembar", "lbr", "lmbr",
    "batang", "btg", "btng", "ruas", "butir", "btr", "ekor", "ikat", "gelas", "gls",
    "cangkir", "cup", "mangkok", "mangkuk", "piring", "centong", "papan", "potong", "ptg",
    "keping", "biji", "bonggol", "genggam", "jumput", "sejumput", "secubit", "cubit",
    "jempol", "sejempol", "cm", "mm", "kotak", "kaleng", "botol", "tangkai", "helai",
    "kuntum", "lonjor", "porsi", "tetes", "slice", "pcs", "sisir", "plastik", "kantong",
    "jari", "ibu", "seruas", "seiris", "seujung", "sepotong", "sepiring", "semangkuk",
    "munjung", "penuh", "bj", "sm", "sdikit", "secangkir", "segelas", "sebungkus", "sebuah",
}

# Kata keterangan / kata tidak penting (dihapus).
STOPWORDS: set[str] = {
    # cara memotong / mengolah
    "haluskan", "dihaluskan", "halus", "iris", "iriskan", "diiris", "irisan", "dipotong",
    "potongan", "cincang", "dicincang", "geprek", "digeprek", "keprek", "dikeprek",
    "memarkan", "dimemarkan", "memar", "parut", "diparut", "serut", "kupas", "dikupas",
    "buang", "dibuang", "bersihkan", "dibersihkan", "cuci", "rendam", "direndam",
    "tumbuk", "ditumbuk", "ulek", "diulek", "dadu", "serong", "memanjang", "bulat",
    "tipis", "kasar", "geprek", "belah", "dibelah", "rajang", "dirajang", "suwir", "disuwir",
    # ukuran / kondisi
    "besar", "kecil", "sedang", "ukuran", "uk", "panjang", "segar", "fresh", "matang",
    "hangat", "dingin", "sisa", "beku", "instan", "bubuk", "powder", "siap", "pakai",
    "kocok", "lepas", "utuh", "pulen", "kemarin", "lembek", "bersih", "mentah", "geprak",
    "parutan", "kulitnya", "kepalanya", "kemasan", "kualitas", "bagus",
    "menumis", "menggoreng", "digoreng", "merebus", "direbus", "sebentar", "setengah",
    "menjadi", "mendidih", "dikocok", "dilarutkan", "larutkan", "melintang", "sesuaikan",
    "disisir", "segenggam", "seikat", "secuil", "butiran", "saori", "segitiga", "unsalted",
    # takaran samar
    "secukupnya", "scukupnya", "seckpnya", "sckpnya", "secukupny", "sckp", "sdikit",
    "sedikit", "banyak", "agak", "kurleb", "sekitar", "kira", "lebih", "kurang",
    # kata pengisi
    "optional", "opsional", "bila", "jika", "kalau", "kalo", "suka", "selera", "sesuai",
    "rasa", "lagi", "saja", "aja", "ya", "aku", "saya", "me", "pake", "boleh", "skip",
    "juga", "dll", "dsb", "bagian", "ambil", "daunnya", "isinya", "airnya", "bijinya",
    "isi", "tanpa", "di", "dan", "atau", "dengan", "dgn", "of",
    # merek umum
    "bango", "abc", "sasa", "royco", "masako", "ajinomoto", "indofood", "sajiku",
    "kobe", "maggi", "blueband", "merk", "merek",
}

# Kata yang memotong sisa kalimat (contoh: "minyak untuk menggoreng" -> "minyak").
CLAUSE_BREAKERS: list[str] = [
    "untuk", "utk", "buat", "yg", "yang", "sampai", "hingga", "merk", "merek", "bisa", "agar",
    "supaya", "biar", "banyaknya", "tergantung", "sesuai", "kalau", "jika", "bila",
]

# Hasil normalisasi yang bukan bahan (header tanpa titik dua, dll.) -> dibuang.
DROP_PHRASES: set[str] = {
    "bumbu", "bahan", "bahan utama", "bumbu halus", "bumbu iris", "bumbu marinasi",
    "marinasi", "pelengkap", "taburan", "topping", "isian", "bahan bahan", "bumbu bumbu",
    "bahan pelengkap", "bumbu pelengkap", "bumbu tumis", "bahan saus", "bahan sambal",
    "secukupnya", "air secukupnya untuk", "bumbu lainnya",
}

# Potongan kata tunggal hasil split yang bukan bahan (contoh: "cabai kering/keriting").
FRAGMENT_WORDS: set[str] = {
    "merah", "putih", "hijau", "kuning", "keriting", "kering", "besar", "kecil", "sedang",
    "segar", "manis", "asin", "pedas", "goreng", "rebus",
}

# Sinonim / slang (frasa -> bentuk baku). Dicocokkan per kata utuh, frasa terpanjang dulu.
SYNONYMS: dict[str, str] = {
    # bawang
    "baput": "bawang putih", "bawput": "bawang putih", "bwg putih": "bawang putih",
    "bwang putih": "bawang putih", "bawang pth": "bawang putih", "b putih": "bawang putih",
    "bamer": "bawang merah", "bawmer": "bawang merah", "bwg merah": "bawang merah",
    "bwang merah": "bawang merah", "bawang mrh": "bawang merah", "b merah": "bawang merah",
    "bawang daun": "daun bawang", "bawang prei": "daun bawang", "prei": "daun bawang",
    "bawang pre": "daun bawang", "bawang bombai": "bawang bombay", "bombai": "bombay",
    "onion": "bawang bombay", "garlic": "bawang putih",
    # cabai
    "cabe": "cabai", "cabay": "cabai", "lombok": "cabai", "chili": "cabai", "ijo": "hijau",
    # telur & nasi & mie
    "telor": "telur", "telur ayam": "telur", "egg": "telur", "eggs": "telur",
    "nasi putih": "nasi", "indomie": "mie", "mie instan": "mie", "mi": "mie", "mie telur": "mie",
    # protein
    "dada ayam": "ayam", "paha ayam": "ayam", "sayap ayam": "ayam", "ayam fillet": "ayam",
    "fillet ayam": "ayam", "ayam filet": "ayam", "ayam dada": "ayam", "filet ayam": "ayam", "daging ayam": "ayam", "chicken": "ayam", "ayam potong": "ayam",
    "beef": "daging sapi", "shrimp": "udang",
    "tahu putih": "tahu", "tahu kuning": "tahu", "tahu coklat": "tahu",
    # bumbu dapur
    "sereh": "serai", "sere": "serai", "kunir": "kunyit", "laos": "lengkuas",
    "saos": "saus", "sauce": "saus",
    "merica bubuk": "merica", "lada": "merica", "lada putih": "merica", "lada hitam": "merica hitam",
    "pepper": "merica", "penyedap rasa": "penyedap", "kaldu bubuk": "penyedap",
    "kaldu ayam bubuk": "penyedap", "micin": "penyedap", "royko": "penyedap", "penyedap ayam": "penyedap",
    "kaldu jamur": "penyedap", "sambel": "sambal", "tomat merah": "tomat", "daun seledri": "seledri", "msg": "penyedap", "vetsin": "penyedap",
    "gula pasir": "gula", "garam dapur": "garam", "garam halus": "garam", "salt": "garam",
    "sugar": "gula", "gula jawa": "gula merah", "gula aren": "gula merah",
    "minyak sayur": "minyak goreng", "minyak makan": "minyak goreng", "oil": "minyak goreng",
    "air putih": "air", "air matang": "air", "water": "air",
    "santan kental": "santan", "santan cair": "santan", "santan kara": "santan", "kara": "santan",
    "butter": "mentega", "margarine": "margarin", "blue band": "margarin",
    "daun jeruk purut": "daun jeruk", "daun kemangi": "kemangi", "jeruk limau": "jeruk nipis",
    "meizena": "maizena", "mayonaise": "mayones", "mayonnaise": "mayones", "mayo": "mayones",
    "tomato": "tomat", "keju cheddar": "keju", "cheese": "keju",
}

# Tambah awalan jika belum ada (contoh: "bombay" -> "bawang bombay", "lele" -> "ikan lele").
PREFIX_WORDS: dict[str, str] = {
    "bombay": "bawang", "rawit": "cabai", "maizena": "tepung", "terigu": "tepung",
    "lele": "ikan", "nila": "ikan", "tongkol": "ikan", "bandeng": "ikan", "gurame": "ikan",
    "gurami": "ikan", "patin": "ikan", "kakap": "ikan", "tuna": "ikan", "salmon": "ikan",
    "kembung": "ikan", "mujair": "ikan", "teri": "ikan", "tenggiri": "ikan", "cakalang": "ikan",
    "dori": "ikan", "bawal": "ikan", "selar": "ikan", "layang": "ikan", "baronang": "ikan",
}

# Sinonim yang hanya berlaku jika seluruh nama bahan persis sama
# (agar "kaki kambing" tidak berubah, tetapi input "kambing" -> "daging kambing").
EXACT_SYNONYMS: dict[str, str] = {
    "sapi": "daging sapi", "kambing": "daging kambing", "cabai cabai": "cabai",
    "kaldu": "penyedap", "kaldu ayam": "penyedap", "kaldu sapi": "penyedap",
}

# Jenis kecap yang sudah spesifik (kata "kecap" lain dianggap kecap manis).
KECAP_TYPES: set[str] = {"manis", "asin", "ikan", "inggris", "asam"}

# Sinonim/slang untuk pencarian NAMA masakan (dipakai pada judul resep & query user).
TITLE_SYNONYMS: dict[str, str] = {
    "nasgor": "nasi goreng", "nasi gr": "nasi goreng", "migor": "mie goreng",
    "mi": "mie", "bakmi": "bakmie", "telor": "telur", "cabe": "cabai", "sereh": "serai",
    "krispy": "krispi", "crispy": "krispi", "kriuk": "krispi", "kare": "kari", "curry": "kari",
    "sambel": "sambal", "rica rica": "rica", "ricarica": "rica", "bombai": "bombay",
    "tumis": "oseng", "osengan": "oseng", "tumisan": "oseng", "sop": "sup", "soup": "sup",
    "egg": "telur", "chicken": "ayam", "beef": "sapi", "shrimp": "udang", "prawn": "udang",
    "fried rice": "nasi goreng", "gule": "gulai", "bergedel": "perkedel", "pergedel": "perkedel",
}

# Bahan yang dianggap selalu tersedia & tidak dihitung dalam skor.
PANTRY_STAPLES: set[str] = {
    "garam", "gula", "air", "minyak goreng", "minyak", "merica", "lada", "penyedap",
    "es batu",
}
