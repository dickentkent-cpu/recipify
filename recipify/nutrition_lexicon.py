"""Kamus untuk estimasi gizi: pemetaan bahan -> kode TKPI dan konversi takaran -> gram.

Sumber nilai gizi: Tabel Komposisi Pangan Indonesia (TKPI) Kemenkes, via panganku.org.
Nilai gizi per 100 g bahan disimpan di data/nutrition/tkpi_nutrients.csv
(dibuat oleh scripts/fetch_tkpi.py dari kode-kode di TKPI_CODES).

Berat per satuan adalah perkiraan rumah tangga (bagian yang dapat dimakan).
"""

from __future__ import annotations

# Bahan hasil normalisasi -> kode TKPI. Bahan yang tidak ada di sini dicocokkan ke
# kunci terpanjang yang menjadi awalannya ("cabai rawit merah" -> "cabai rawit").
TKPI_CODES: dict[str, str] = {
    # --- Unggas ---
    "ayam": "FR0005",                  # Ayam, daging, segar
    "ayam kampung": "FR0041",
    "dada ayam": "FR0043",
    "ayam fillet": "FR0043",
    "fillet ayam": "FR0043",
    "paha ayam": "FR0044",
    "sayap ayam": "FR0045",
    "ceker ayam": "FR0053",
    "ceker": "FR0053",
    "hati ayam": "FR0007",
    "ati ayam": "FR0007",
    "ampela": "FR0069",
    "ati ampela": "FR0007",
    # --- Daging ---
    "daging": "FR0026",                # Sapi, daging, lemak sedang, segar
    "daging sapi": "FR0026",
    "sapi": "FR0026",
    "daging sapi giling": "FP0222",
    "daging giling": "FP0222",
    "iga sapi": "FR0074",
    "iga": "FR0074",
    "buntut sapi": "FR0050",
    "hati sapi": "FR0031",
    "babat": "FR0023",
    "kikil": "FR0087",
    "tetelan": "FR0085",
    "kornet": "FP0015",
    "daging kambing": "FR0019",
    "kambing": "FR0019",
    "iga kambing": "FR0073",
    # --- Telur ---
    "telur": "HR0002",                 # Telur ayam ras, segar
    "telur ayam": "HR0002",
    "telur rebus": "HR0002",
    "telur ayam kampung": "HR0001",
    "telur puyuh": "HR0011",
    "telur bebek": "HR0008",
    "putih telur": "HR0004",
    "kuning telur": "HR0003",
    "telur asin": "HP0008",
    # --- Kedelai ---
    "tahu": "CP0061",                  # Tahu, mentah
    "tahu cina": "CP0160",
    "tahu sutra": "CP0160",
    "tahu jepang": "CP0160",
    "tempe": "CP0077",                 # Tempe kedelai murni, mentah
    "tauco": "CP0065",
    # --- Seafood ---
    "udang": "GR0084",
    "ebi": "GP0051",                   # Udang kering
    "rebon": "GR0080",
    "cumi": "GR0003",
    "cumi cumi": "GR0003",
    "kerang": "GR0074",
    "kerang hijau": "GR0301",
    "kepiting": "GR0073",
    "ikan": "GR0050",                  # Ikan kembung (ikan umum)
    "ikan kembung": "GR0050",
    "ikan tongkol": "GR0070",
    "tongkol": "GR0070",
    "ikan tuna": "GR0203",
    "tuna": "GR0203",
    "ikan lele": "GR0312",
    "lele": "GR0312",
    "ikan patin": "GR0053",
    "ikan nila": "GR0164",
    "ikan gurame": "GR0098",
    "ikan gurami": "GR0098",
    "gurame": "GR0098",
    "ikan bandeng": "GR0007",
    "bandeng": "GR0007",
    "ikan teri": "GP0040",             # Teri nasi kering
    "teri": "GP0040",
    "teri medan": "GP0040",
    "ikan mas": "GR0046",
    "ikan kakap": "GR0030",
    "ikan tenggiri": "GR0334",
    "tenggiri": "GR0334",
    "ikan salmon": "GR0245",
    "salmon": "GR0245",
    "ikan cakalang": "GR0019",
    "ikan mujair": "GR0048",
    "ikan gabus": "GR0025",
    "ikan bawal": "GR0012",
    "ikan layang": "GR0039",
    "ikan dori": "GR0145",
    "ikan kerapu": "GR0174",
    "ikan sarden": "GP0049",
    "sarden": "GP0049",
    # --- Olahan daging ---
    "bakso": "FP0149",
    "bakso sapi": "FP0149",
    "bakso ayam": "FP0146",
    "bakso ikan": "GP0099",
    "sosis": "FP0413",
    "sosis ayam": "FP0413",
    "sosis sapi": "FP0409",
    # --- Karbohidrat ---
    "nasi": "AP0001",
    "nasi putih": "AP0001",
    "beras": "AR0001",
    "mie": "AP0021",                   # Mi basah
    "mie basah": "AP0021",
    "mie kuning": "AP0021",
    "mie kering": "AP0022",
    "mie instan": "AP0288",
    "indomie": "AP0288",
    "bihun": "AP0006",
    "roti tawar": "AP0345",
    "roti": "AP0345",
    "kentang": "BR0013",
    "jagung": "AR0022",
    "jagung manis": "AR0022",
    "tepung": "AP0025",
    "tepung terigu": "AP0025",
    "tepung serbaguna": "AP0025",
    "tepung beras": "AP0004",
    "tepung maizena": "AP0376",
    "maizena": "AP0376",
    "tepung tapioka": "BP0070",
    "tapioka": "BP0070",
    "tepung kanji": "BP0070",
    "kanji": "BP0070",
    "tepung sagu": "BP0198",
    "sagu": "BP0198",
    "tepung roti": "AP0377",
    "tepung panir": "AP0377",
    "tepung bumbu": "AP0372",
    "kulit lumpia": "AP0269",
    "kulit pangsit": "AP0269",
    # --- Bumbu dasar ---
    "bawang putih": "NR0008",
    "bawang merah": "NR0007",
    "bawang goreng": "NR0007",
    "bawang bombay": "DR0007",
    "daun bawang": "DR0005",
    "cabai": "NR0014",
    "cabai merah": "NR0014",
    "cabai rawit": "NR0015",
    "cabai hijau": "NR0012",
    "cabai keriting": "NR0050",
    "cabai merah keriting": "NR0050",
    "tomat": "DR0161",
    "tomat hijau": "DR0162",
    "jahe": "NR0018",
    "kunyit": "NR0022",
    "kencur": "NR0084",
    "lengkuas": "NP0048",
    "serai": "NR0073",
    "daun serai": "NR0073",
    "daun salam": "NR0071",
    "salam": "NR0071",
    "daun jeruk": "NR0063",
    "kemiri": "NR0019",
    "ketumbar": "NR0020",
    "merica": "NR0089",
    "lada": "NR0089",
    "pala": "NR0024",
    "kayu manis": "NR0082",
    "cengkeh": "NR0016",
    "kapulaga": "NR0081",
    "bunga lawang": "NR0047",
    "jinten": "NR0080",
    "jintan": "NR0080",
    "asam jawa": "NR0031",
    "asam kandis": "NR0004",
    "belimbing wuluh": "DR0174",
    "terasi": "NP0011",
    "garam": "NR0077",
    # --- Saus & kecap ---
    # "Kecap" (NP0005) di TKPI hanya 71 kkal (mirip kecap asin); kecap manis ~300 kkal.
    "kecap manis": "NP0120",
    "kecap asin": "NP0116",
    "kecap ikan": "NP0117",
    "kecap inggris": "NP0118",
    "saus tiram": "NP0156",
    "saus tomat": "NP0009",
    "saus sambal": "NP0154",
    "saus cabai": "NP0154",
    "saus pedas": "NP0154",
    "saus teriyaki": "NP0155",
    "sambal": "NP0150",
    "mayones": "KP0008",
    "mayonaise": "KP0008",
    # --- Gula ---
    "gula": "MP0007",
    "gula pasir": "MP0007",
    "gula putih": "MP0007",
    "gula merah": "MP0006",
    "gula jawa": "MP0006",
    "gula aren": "MP0005",
    "madu": "MP0010",
    # --- Lemak & santan ---
    "minyak": "KR0012",
    "minyak goreng": "KR0012",
    "minyak sayur": "KR0012",
    "minyak wijen": "KR0013",
    "minyak zaitun": "KR0014",
    "mentega": "KP0002",
    "margarin": "KP0001",
    "santan": "KP0003",
    "santan encer": "KP0003",
    "santan kental": "KP0004",
    "kelapa": "KR0015",
    "kelapa parut": "KR0015",
    # --- Susu ---
    "susu": "JP0056",
    "susu cair": "JP0056",
    "susu uht": "JP0056",
    "susu kental manis": "JP0007",
    "keju": "JP0003",
    "keju cheddar": "JP0033",
    # --- Sayur ---
    "wortel": "DR0166",
    "buncis": "DR0013",
    "kol": "DR0044",
    "kubis": "DR0044",
    "sawi": "DR0141",
    "sawi hijau": "DR0141",
    "sawi putih": "DR0142",
    "brokoli": "DR0177",
    "kembang kol": "DR0113",
    "toge": "DR0148",
    "tauge": "DR0148",
    "taoge": "DR0148",
    "kangkung": "DR0100",
    "bayam": "DR0008",
    "labu siam": "DR0123",
    "terong": "DR0154",
    "terong ungu": "DR0159",
    "pare": "DR0103",
    "timun": "DR0109",
    "mentimun": "DR0109",
    "kacang panjang": "DR0097",
    "jamur": "DR0090",
    "jamur tiram": "DR0090",
    "jamur kancing": "DR0268",
    "jamur kuping": "DR0088",
    "jamur enoki": "DR0343",
    "paprika": "DR0310",
    "paprika merah": "DR0310",
    "paprika hijau": "DR0351",
    "daun pepaya": "DR0065",
    "kemangi": "DP0316",
    "seledri": "DR0147",
    "petai": "DR0134",
    "pete": "DR0134",
    "jengkol": "DR0093",
    # --- Buah ---
    "jeruk nipis": "ER0040",
    "jeruk limau": "ER0040",
    "lemon": "ER0052",
    "jeruk lemon": "ER0052",
    "nanas": "ER0070",
    # --- Kacang & lain-lain ---
    "kacang": "CR0070",
    "kacang tanah": "CR0070",
    "emping": "CP0024",
    "wijen": "CR0052",
    "cuka": "NP0004",
    "petis": "NP0008",
    "petis udang": "NP0008",
    "soun": "AP0006",
    # --- Ejaan lain yang sering muncul di dataset ---
    "air asam jawa": "NR0031",
    "asem jawa": "NR0031",
    "air jeruk nipis": "ER0040",
    "perasan jeruk nipis": "ER0040",
    "kayumanis": "NR0082",
    "lengkoas": "NP0048",
    "serei": "NR0073",
    "mrica": "NR0089",
    "cengkih": "NR0016",
    "kembang lawang": "NR0047",
    "pekak": "NR0047",
    "tumbar": "NR0020",
    "sledri": "DR0147",
    "daun sledri": "DR0147",
    "daun seledri": "DR0147",
    "daun sop": "DR0147",
    "kecambah": "DR0148",
    "daun kol": "DR0044",
    "olive minyak goreng": "KR0014",
    "kulit ayam": "FR0089",
    "kaldu bubuk": "NP0108",
    "air kaldu": "NP0112",
    "kaldu": "NP0112",
}

# Bahan yang sengaja tidak dihitung (tanpa kalori berarti / bukan bahan makanan).
NUTRITION_IGNORE: set[str] = {
    "air", "air es", "air panas", "air hangat", "es batu", "penyedap", "penyedap rasa",
    "tusuk sate", "daun pisang", "korek api", "tulang", "bumbu penyedap", "vetsin", "msg",
}

# Berat rata-rata 1 buah / butir / ekor / potong (gram, bagian yang dapat dimakan).
PIECE_GRAMS: dict[str, float] = {
    "telur": 55, "telur puyuh": 10, "telur bebek": 65, "telur asin": 60,
    "putih telur": 33, "kuning telur": 17,
    "bawang putih": 5, "bawang merah": 6, "bawang bombay": 150,
    "cabai": 8, "cabai merah": 10, "cabai rawit": 2, "cabai hijau": 10, "cabai keriting": 5,
    "tomat": 80, "kentang": 150, "wortel": 80, "jagung": 150,
    "jeruk nipis": 30, "lemon": 80, "kemiri": 3,
    "daun salam": 0.5, "daun jeruk": 0.3, "serai": 15, "jahe": 10, "kunyit": 10,
    "lengkuas": 15, "kencur": 5, "daun bawang": 10, "seledri": 5,
    "kayu manis": 3, "cengkeh": 0.2, "kapulaga": 0.3, "bunga lawang": 1, "pala": 3,
    "tahu": 60, "tempe": 200, "sosis": 30, "bakso": 15, "kornet": 200,
    "ayam": 600, "ikan": 300, "ikan lele": 150, "lele": 150, "ikan teri": 5,   # per ekor
    "paha ayam": 120, "dada ayam": 200, "sayap ayam": 50, "ceker ayam": 30, "ceker": 30,
    "udang": 15, "cumi": 80, "kepiting": 200,
    "paprika": 150, "timun": 150, "terong": 200, "labu siam": 250, "brokoli": 300,
    "kembang kol": 300, "kol": 800, "sawi": 300, "petai": 4,
    "roti tawar": 25, "mie instan": 85, "indomie": 85, "kulit lumpia": 15, "kulit pangsit": 5,
}

# Berat untuk satuan tertentu yang khas per bahan (gram), dipakai sebelum UNIT_GRAMS.
INGREDIENT_UNIT_GRAMS: dict[tuple[str, str], float] = {
    ("tempe", "papan"): 250, ("tempe", "potong"): 50,
    ("tahu", "potong"): 50, ("tahu", "kotak"): 100,
    ("ayam", "potong"): 100, ("ikan", "potong"): 100, ("daging", "potong"): 50,
    ("tepung serbaguna", "bungkus"): 80, ("tepung terigu", "bungkus"): 250,
    ("kangkung", "ikat"): 250, ("bayam", "ikat"): 200, ("sawi", "ikat"): 250,
    ("kemangi", "ikat"): 30, ("daun bawang", "ikat"): 100, ("seledri", "ikat"): 50,
    ("petai", "papan"): 60,
    ("santan", "bungkus"): 65, ("santan", "sachet"): 65, ("santan kental", "bungkus"): 65,
    ("tepung bumbu", "bungkus"): 80, ("mie instan", "bungkus"): 85, ("indomie", "bungkus"): 85,
    ("kecap manis", "bungkus"): 15, ("saus sambal", "bungkus"): 9, ("saus tomat", "bungkus"): 9,
    ("nasi", "piring"): 200, ("nasi", "mangkok"): 200, ("nasi", "centong"): 100,
    ("mentega", "sdm"): 14, ("margarin", "sdm"): 14,
    ("tepung terigu", "sdm"): 8, ("tepung", "sdm"): 8, ("tepung maizena", "sdm"): 8,
    ("tepung tapioka", "sdm"): 8, ("tepung beras", "sdm"): 8, ("gula", "sdm"): 12,
    ("garam", "sdt"): 5, ("gula", "sdt"): 4,
}

# Berat umum per satuan (gram). Satuan "hitungan" (buah, butir, ekor, ...) memakai PIECE_GRAMS.
UNIT_GRAMS: dict[str, float] = {
    "gr": 1, "grm": 1, "gram": 1, "g": 1, "kg": 1000, "kilo": 1000, "ons": 100,
    "ml": 1, "cc": 1, "liter": 1000, "ltr": 1000, "lt": 1000, "l": 1000,
    "sdm": 12, "sdmk": 12, "sdt": 4, "sdtk": 4,
    "gelas": 200, "gls": 200, "cup": 200, "cangkir": 200, "mangkok": 250, "mangkuk": 250,
    "piring": 250, "centong": 100, "bungkus": 50, "bks": 50, "sachet": 20, "saset": 20,
    "kaleng": 400, "botol": 140, "ikat": 150, "papan": 250, "ruas": 10,
    "siung": 5, "lembar": 0.5, "lbr": 0.5, "batang": 10, "btg": 10, "genggam": 30,
    "jumput": 0.5, "sejumput": 0.5, "secubit": 0.5, "cubit": 0.5,
    "potong": 50,  # "2 potong ayam" != 2 ekor ayam; berat khas per bahan ada di INGREDIENT_UNIT_GRAMS
}

# Singkatan satuan -> bentuk baku (agar INGREDIENT_UNIT_GRAMS cukup ditulis sekali).
UNIT_ALIASES: dict[str, str] = {
    "bks": "bungkus", "bgks": "bungkus", "bngks": "bungkus", "pak": "bungkus", "pack": "bungkus",
    "ptg": "potong", "btr": "butir", "bh": "buah", "bj": "biji", "lbr": "lembar", "lmbr": "lembar",
    "btg": "batang", "btng": "batang", "sct": "sachet", "saset": "sachet", "gls": "gelas",
    "grm": "gr", "gram": "gr", "g": "gr", "kilo": "kg", "ltr": "liter", "lt": "liter", "l": "liter",
    "sdmk": "sdm", "sdtk": "sdt", "mangkuk": "mangkok",
}

# Satuan hitungan: berat diambil dari PIECE_GRAMS bahannya.
COUNT_UNITS: set[str] = {
    "buah", "butir", "biji", "ekor", "pcs", "keping", "kotak", "bonggol", "tangkai", "sisir",
    "lonjor",
}

# Takaran bila resep tidak menulis jumlah ("garam secukupnya").
DEFAULT_GRAMS: dict[str, float] = {
    "garam": 3, "merica": 1, "lada": 1, "gula": 5, "minyak": 15, "minyak goreng": 15,
    "kecap manis": 15, "kecap asin": 5, "saus tiram": 10, "saus tomat": 15, "saus sambal": 15,
    "ketumbar": 2, "kunyit": 5, "jahe": 5, "lengkuas": 5, "kemiri": 6, "daun salam": 1,
    "daun jeruk": 1, "serai": 15, "daun bawang": 10, "seledri": 5, "bawang goreng": 5,
    "terasi": 3, "pala": 1, "santan": 200, "nasi": 200,
}
FALLBACK_GRAMS: float = 10.0       # takaran bila bahan & satuan tidak dikenal
MAX_ITEM_GRAMS: float = 2000.0     # batas atas per bahan agar salah tulis tidak merusak total

# Minyak untuk menggoreng tidak terserap semua: hitung maksimal sekian gram.
FRYING_OIL_GRAMS: float = 20.0
FRYING_WORDS: tuple[str, ...] = ("menggoreng", "goreng", "deep fry")

# Kata yang berarti angka.
WORD_NUMBERS: dict[str, float] = {
    "setengah": 0.5, "seperempat": 0.25, "satu": 1, "dua": 2, "tiga": 3, "empat": 4,
    "lima": 5, "enam": 6, "sebuah": 1, "sebutir": 1, "seekor": 1, "sepotong": 1,
    "seikat": 1, "sebungkus": 1, "segenggam": 1, "seruas": 1, "secangkir": 1, "segelas": 1,
}

# Acuan Label Gizi (ALG) BPOM 2016 untuk kelompok umum, dipakai untuk menghitung % kebutuhan.
DAILY_VALUES: dict[str, float] = {
    "energi_kkal": 2150, "protein_g": 60, "lemak_g": 67, "karbohidrat_g": 325, "serat_g": 30,
}

# Perkiraan jumlah porsi: total berat bahan padat / gram per porsi.
GRAMS_PER_SERVING: float = 150.0
MIN_SERVINGS: int = 1
MAX_SERVINGS: int = 8
