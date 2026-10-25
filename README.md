# 🍳 Recipify

Aplikasi rekomendasi resep masakan Indonesia berbasis AI. Pengguna cukup mengetik bahan yang dimiliki, lalu Recipify menampilkan resep yang paling cocok. Setiap resep dilengkapi **skor kecocokan**, **bahan yang kurang**, **saran pengganti**, **Cook Mode** langkah demi langkah, dan **Asisten Masak AI** yang bisa diajak chat.

Project AOL mata kuliah Artificial Intelligence. Konteks lengkap project ada di [RECIPIFY_CONTEXT.md](RECIPIFY_CONTEXT.md).

## Cara Menjalankan

Butuh **Python 3.10+**.

```bash
# 1. (opsional) buat virtual environment
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate

# 2. install library
pip install -r requirements.txt

# 3. siapkan data & model
python scripts/clean_data.py      # data/raw/*.csv -> data/processed/recipes_clean.csv
python scripts/build_index.py     # fit TF-IDF -> models/tfidf_index.joblib

# 4. jalankan aplikasi
streamlit run app.py
```

Aplikasi akan terbuka di `http://localhost:8501`. Kalau langkah 3 dilewati, aplikasi tetap menjalankan cleaning secara otomatis saat pertama dibuka (sekitar beberapa detik).

### Mengaktifkan Asisten Masak AI (opsional)

1. Buat API key gratis di [Google AI Studio](https://aistudio.google.com/apikey).
2. Salin `.env.example` menjadi `.env`, lalu isi `GEMINI_API_KEY=...`.
3. Jalankan ulang `streamlit run app.py`.

Tanpa API key, semua fitur tetap berjalan. Hanya chat yang menampilkan pesan "Asisten AI sedang tidak tersedia".

### Evaluasi

```bash
python scripts/evaluate.py        # Precision@10, Recall@10, Hit Rate@10 -> docs/evaluation_results.txt
```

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
4. **Asisten Masak (LLM Gemini)**: prompt berisi resep aktif, langkah saat ini, bahan user, dan 10 chat terakhir (grounding), plus guardrails (hanya topik memasak, utamakan keamanan pangan).

## Struktur Project

```
├── app.py                  # UI Streamlit (Cari → Hasil → Masak)
├── recipify/               # logika AI (tanpa Streamlit)
│   ├── config.py           # path & konstanta (ALPHA, BETA, TOP_K, ...)
│   ├── lexicon.py          # kamus satuan, stopwords, sinonim, pantry
│   ├── preprocessing.py    # normalisasi bahan & input user
│   ├── dataset.py          # load & cleaning dataset
│   ├── recommender.py      # TF-IDF + cosine + coverage
│   ├── substitutions.py    # aturan substitusi bahan
│   └── assistant.py        # prompt builder + call_llm + guardrails
├── scripts/                # clean_data.py, build_index.py, evaluate.py
├── data/raw/               # 8 CSV asli Kaggle (jangan diubah)
├── docs/                   # hasil evaluasi
├── .streamlit/config.toml  # tema warna
├── requirements.txt
└── .env.example
```

## Dataset

[Indonesian Food Recipes](https://www.kaggle.com/datasets/canggih/indonesian-food-recipes) oleh Canggih P Wibowo (scraping Cookpad Indonesia), 8 kategori dengan total 15.641 resep.
