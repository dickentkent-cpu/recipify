# 🍳 Recipify

Website rekomendasi resep masakan Indonesia berbasis AI: **https://recipify-ashy-seven.vercel.app**. Pengguna bisa mencari resep dengan dua cara: mengetik **bahan yang dimiliki**, atau mengetik **nama masakan** (tahan typo & slang, misalnya `nasgor` atau `nasi gorng`). Setiap resep dilengkapi **skor kecocokan**, **bahan yang kurang**, **saran pengganti**, **perkiraan gizi per porsi** (dari Tabel Komposisi Pangan Indonesia, Kemenkes), **Cook Mode** langkah demi langkah, dan **Asisten Masak AI** yang menjawab pertanyaan seputar resep.

Project AOL mata kuliah Artificial Intelligence. Konteks lengkap project ada di [RECIPIFY_CONTEXT.md](RECIPIFY_CONTEXT.md).

## Cara Menjalankan

Website siap pakai ada di `website/dist/`. Untuk membukanya di komputer sendiri (butuh **Python 3.10+**):

```bash
python -m http.server 8600 --directory website/dist
```

Lalu buka `http://localhost:8600`.

### Membangun ulang data dan website

Hanya perlu kalau dataset, rumus, atau halaman website berubah.

```bash
# 1. (opsional) buat virtual environment
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate

# 2. install library
pip install -r requirements.txt

# 3. siapkan data
python scripts/clean_data.py      # data/raw/*.csv -> data/processed/recipes_clean.csv

# 4. bangun website
python scripts/export_website.py  # tulis website/dist/
```

Detail website dan cara deploy ada di [website/README.md](website/README.md).

Data gizi (`data/nutrition/tkpi_nutrients.csv`) sudah ikut di repo. Script `python scripts/fetch_tkpi.py` hanya perlu dijalankan kalau kamus `TKPI_CODES` di `recipify/nutrition_lexicon.py` ditambah; script hanya mengambil kode yang belum ada dari [panganku.org](https://www.panganku.org).

### Evaluasi

```bash
python scripts/evaluate.py               # rekomendasi dari bahan: Precision@10, Recall@10, Hit Rate@10
python scripts/evaluate_title_search.py  # cari nama masakan: Precision@10, MRR, Hit Rate vs baseline
node scripts/evaluate_assistant.js uji   # asisten masak: ketepatan mengenali pertanyaan (butuh Node.js)
```

Hasil dua skrip Python disimpan di `docs/evaluation_results.txt` dan `docs/evaluation_title_search.txt`.

## Cara Kerja

```
Input bahan -> Normalisasi (NLP) -> TF-IDF -> Cosine + Coverage -> Top-10 -> Cook Mode + Asisten AI
```

1. **Normalisasi bahan (NLP)**: lowercase, hapus angka/satuan/keterangan, kamus slang (`baput` → `bawang putih`, `telor` → `telur`), dan fuzzy matching Levenshtein untuk typo (`bawng putih` → `bawang putih`).
2. **TF-IDF**: setiap resep menjadi vektor bahan. Bahan yang khas mendapat bobot lebih tinggi daripada bahan umum.
3. **Skor**: `Final = 0.6 × Coverage + 0.4 × Cosine`
   - *Coverage* = bahan utama resep yang dimiliki / total bahan utama resep
   - *Cosine* = kemiripan vektor TF-IDF bahan user dengan bahan resep
   - Garam, gula, air, minyak, merica, dan penyedap dianggap selalu ada.
   - Resep dengan kurang dari 3 bahan utama (mis. telur rebus) tidak direkomendasikan.
4. **Asisten Masak**: kalimat dibakukan, lalu dibandingkan dengan contoh pertanyaan 21 maksud (TF-IDF + cosine similarity, dibantu aturan kata kunci). Jawaban disusun dari resep aktif, gizi, dan aturan bahan pengganti. Berjalan di browser tanpa API eksternal; pertanyaan yang tidak dikenali ditolak.

### Cari dari nama masakan

```
Query -> Normalisasi + kamus slang -> TF-IDF karakter n-gram -> Cosine + Word Coverage -> Top-10
```

- **Normalisasi**: lowercase, buang emoji/angka, slang (`nasgor` → `nasi goreng`, `telor` → `telur`, `sop` → `sup`).
- **TF-IDF karakter n-gram** (3–5 huruf): judul dipecah per potongan huruf, jadi typo seperti `nasi gorng` tetap mirip dengan `nasi goreng`.
- **Skor**: `0.7 × Cosine + 0.3 × Word Coverage`. Word Coverage adalah porsi kata query yang ada di judul (sama persis, atau typo dengan Levenshtein ratio ≥ 85). Skor < 0.35 tidak ditampilkan. Hasil yang hampir seri diurutkan berdasarkan jumlah Loves.
- **Evaluasi** (20 query: normal, slang, typo): Hit Rate@10 100%. Pencarian teks biasa (baseline) hanya 20% untuk query typo.

### Perkiraan gizi per resep

```
Baris bahan -> jumlah + satuan -> gram -> kode TKPI -> gizi per 100 g x gram -> / jumlah porsi
```

1. **Parsing takaran**: `1 1/2 sdm kecap`, `1/2 kg ayam`, `3 btr telur`, `secukupnya garam`. Pecahan diubah ke desimal, singkatan satuan dibakukan (`bks` → `bungkus`).
2. **Konversi ke gram**: kamus satuan umum (sdm = 12 g) dan berat khas per bahan (1 butir telur = 55 g, 1 potong ayam = 100 g). Minyak untuk menggoreng dihitung maksimal 20 g yang terserap.
3. **Pencocokan TKPI**: 175 bahan TKPI Kemenkes (diambil dari panganku.org) dipetakan ke nama bahan hasil normalisasi. Rata-rata 92% bahan per resep ditemukan.
4. **Porsi**: dataset tidak mencantumkan porsi, jadi diperkirakan dari total berat bahan padat (±150 g per porsi, 1–8 porsi). Pengguna bisa mengubahnya.
5. **Hasil**: energi, protein, lemak, karbohidrat, dan serat (plus % Acuan Label Gizi BPOM), juga kalsium, zat besi, dan natrium, serta **tingkat keyakinan** (tinggi/sedang/rendah) berdasarkan banyaknya bahan yang ketemu dan takaran yang jelas.

Ini **perkiraan**, bukan angka laboratorium. Resep Cookpad sering menulis "secukupnya", dan nilai TKPI adalah bahan mentah.

## Struktur Project

```
├── website/                # website: desain, mesin asisten, dan dist/ siap deploy
├── recipify/               # logika AI (Python): pengolah data & pengujian
│   ├── config.py           # path & konstanta (ALPHA, BETA, TOP_K, ...)
│   ├── lexicon.py          # kamus satuan, stopwords, sinonim, pantry
│   ├── preprocessing.py    # normalisasi bahan & input user
│   ├── dataset.py          # load & cleaning dataset
│   ├── recommender.py      # TF-IDF + cosine + coverage
│   ├── title_search.py     # cari nama masakan: TF-IDF karakter n-gram + word coverage
│   ├── nutrition.py        # parsing takaran -> gram -> gizi TKPI per porsi
│   ├── nutrition_lexicon.py# kamus bahan -> kode TKPI, berat per satuan
│   └── substitutions.py    # aturan substitusi bahan
├── scripts/                # clean_data.py, build_index.py, build_web_data.py,
│                           # export_website.py, fetch_tkpi.py, evaluate*.py, evaluate_assistant.js
├── data/raw/               # 8 CSV asli Kaggle (jangan diubah)
├── data/nutrition/         # tkpi_nutrients.csv (gizi per 100 g dari TKPI)
├── docs/                   # hasil evaluasi
├── vercel.json             # pengaturan deploy
└── requirements.txt
```

## Dataset

- **Resep**: [Indonesian Food Recipes](https://www.kaggle.com/datasets/canggih/indonesian-food-recipes) oleh Canggih P Wibowo (scraping Cookpad Indonesia), 8 kategori dengan total 15.641 resep.
- **Gizi**: [Tabel Komposisi Pangan Indonesia (TKPI)](https://www.panganku.org), Kementerian Kesehatan RI. Nilai per 100 g bahan yang dapat dimakan, 175 bahan dipakai.
