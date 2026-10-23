# Recipify — Project Context

Gabungan 4 file steering (`.kiro/steering/`): product, tech, structure, data.


---

# Recipify — Product Context

## Ringkasan
**Recipify** adalah aplikasi rekomendasi resep berbasis AI. User memasukkan bahan yang dimiliki, sistem mengembalikan resep yang paling cocok beserta **skor kecocokan**, **bahan yang kurang**, **saran substitusi**, **langkah memasak step-by-step (Cook Mode)**, dan **AI Cooking Assistant** yang bisa diajak chat saat memasak.

Proyek ini adalah tugas kelompok **AOL (Assurance of Learning) mata kuliah Artificial Intelligence** dan akan dipresentasikan ke dosen (±10 menit). Prioritas: prototype yang **berjalan, mudah didemokan, dan bisa dijelaskan secara akademis** — bukan produk production-grade.

## Target User
Mahasiswa / anak kos dan orang yang sering bingung mau masak apa dengan bahan seadanya.

## Fitur Inti (MVP)
1. **Input bahan** — teks bebas, dipisah koma (contoh: `telur, nasi, kecap, bawang`). Toleran typo & slang (`baput` → `bawang putih`).
2. **Rekomendasi resep** — Top-K resep (default K=10) diurutkan berdasarkan skor akhir.
3. **Skor kecocokan** — ditampilkan dalam persen per resep.
4. **Bahan yang kurang** — daftar bahan resep yang tidak dimiliki user, diurutkan berdasarkan kepentingan (bobot TF-IDF).
5. **Saran substitusi** — rule-based (contoh: jeruk nipis → cuka, santan → susu).
6. **Cook Mode** — tampilkan langkah satu per satu (Next/Prev).
7. **AI Cooking Assistant (chat)** — LLM yang menjawab pertanyaan seputar resep yang sedang dimasak ("abis masukin garam terus gimana?").

## Komponen AI (yang dijelaskan ke dosen)
- **NLP – Ingredient Normalization**: lowercase, hapus angka/satuan/isi kurung, kamus sinonim, fuzzy matching (RapidFuzz / Levenshtein).
- **Content-Based Recommendation**: vektor bahan dengan **TF-IDF** + **Cosine Similarity**.
- **Scoring**:
  - `Coverage = jumlah bahan utama resep yang dimiliki / total bahan utama resep`
  - `Final Score = 0.6 × Coverage + 0.4 × Cosine`
  - Tie-breaker: `Loves` (popularitas).
  - **Pantry staples** dianggap selalu tersedia & tidak dihitung: garam, gula, air, minyak goreng, merica/lada, penyedap.
- **LLM Grounding (simple RAG / context injection)**: system prompt berisi resep aktif, langkah saat ini, bahan user, + 10 pesan chat terakhir.
- **Guardrails**: tolak pertanyaan di luar topik masak; utamakan keamanan pangan (kematangan daging/ayam, alergi).

## Evaluasi
- **Precision@K / Recall@K** dengan test case manual (contoh: `telur, nasi, kecap, bawang` → harus muncul *Nasi Goreng*).
- **User testing** 10–20 orang, kuesioner skala Likert (relevansi, kemudahan, kegunaan chat).

## Batasan (disebut di presentasi)
- Dataset berfokus pada masakan berbasis protein (8 kategori: ayam, ikan, kambing, sapi, tahu, telur, tempe, udang); minim sayur, dessert, minuman.
- Resep dari Cookpad (user-generated) → kualitas & format bervariasi.

## Future Work
Pengenalan bahan via foto (CNN/YOLO), personalisasi / collaborative filtering (dataset Food.com), voice (STT/TTS), tombol pertanyaan cepat, filter diet/alergi.

## Aturan untuk Agent
- **Jawab dan tulis dokumentasi dalam Bahasa Indonesia** (istilah teknis boleh bahasa Inggris). Kode, nama variabel, dan fungsi dalam bahasa Inggris.
- Utamakan solusi sederhana yang mudah dijelaskan saat presentasi; hindari over-engineering.
- Jangan menambahkan test otomatis kecuali diminta.

---

# Recipify — Tech Stack & Konvensi

## Stack
| Bagian | Pilihan |
|---|---|
| Bahasa | Python 3.10+ |
| Data | pandas |
| ML / NLP | scikit-learn (`TfidfVectorizer`, `cosine_similarity`), RapidFuzz |
| UI prototype | **Streamlit** (`st.chat_input`, `st.chat_message`, `st.session_state`) |
| LLM | **Google Gemini** (free tier, default) — alternatif: OpenAI atau Ollama (lokal). Harus bisa diganti lewat config. |
| Penyimpanan | CSV (`data/processed/recipes_clean.csv`), model disimpan dengan `joblib` |
| Config / secret | `.env` + `python-dotenv` (`LLM_PROVIDER`, `GEMINI_API_KEY`, `OPENAI_API_KEY`, `LLM_MODEL`) |

`requirements.txt` minimal: `pandas`, `scikit-learn`, `rapidfuzz`, `streamlit`, `python-dotenv`, `joblib`, `google-genai` (+ `openai` jika dipakai).

## Perintah Umum
```bash
pip install -r requirements.txt
python scripts/clean_data.py          # raw CSV -> data/processed/recipes_clean.csv
python scripts/build_index.py         # fit TF-IDF -> models/tfidf.joblib
streamlit run app.py                  # jalankan prototype
```
Catatan sandbox: jangan menjalankan `streamlit run` dari tool bash (proses long-running) — minta user menjalankannya sendiri.

## Konvensi Kode
- Kode, nama fungsi, variabel: **bahasa Inggris**, `snake_case`; docstring & komentar boleh Bahasa Indonesia.
- Type hints di semua fungsi publik.
- Logika AI ada di package `recipify/` dan **tidak bergantung pada Streamlit** — `app.py` hanya UI yang memanggil fungsi package.
- Path file pakai `pathlib.Path` relatif terhadap root project; jangan hardcode path absolut.
- API key **tidak pernah** di-commit; `.env` masuk `.gitignore`, sediakan `.env.example`.
- Pemanggilan LLM dibungkus satu fungsi `call_llm(messages) -> str` agar provider mudah diganti; tangani error/timeout dengan pesan ramah ke user.
- Cache berat di Streamlit: `@st.cache_resource` untuk model/index, `@st.cache_data` untuk DataFrame.

## Antarmuka Fungsi Utama (kontrak)
```python
# recipify/preprocessing.py
def normalize_ingredient(text: str) -> str | None: ...        # "2 siung bawang putih (haluskan)" -> "bawang putih"; header -> None
def parse_ingredients(raw: str) -> list[str]: ...             # split "--", normalize, dedupe
def parse_user_input(text: str, vocab: set[str]) -> list[str]: ...  # koma-separated + fuzzy match ke vocab

# recipify/recommender.py
class Recommender:
    def __init__(self, recipes: pd.DataFrame): ...
    def recommend(self, user_ingredients: list[str], k: int = 10) -> list[dict]: ...
    # dict: id, title, score, coverage, cosine, missing (list[str]), loves, url

# recipify/substitutions.py
def suggest_substitutes(ingredient: str) -> list[str]: ...

# recipify/assistant.py
def build_system_prompt(recipe: dict, current_step: int, user_ingredients: list[str]) -> str: ...
def ask_cooking_assistant(recipe, current_step, user_ingredients, chat_history, question) -> str: ...
def call_llm(messages: list[dict]) -> str: ...
```

---

# Recipify — Struktur Project

```
recipify-project/               (root workspace)
├── app.py                      # Streamlit UI: input bahan, hasil, Cook Mode, chat
├── recipify/                   # package logika AI (tanpa dependensi Streamlit)
│   ├── __init__.py
│   ├── config.py               # path, konstanta (ALPHA=0.6, BETA=0.4, TOP_K=10), load .env
│   ├── preprocessing.py        # normalisasi bahan & input user
│   ├── lexicon.py              # UNITS, STOPWORDS, SYNONYMS, PANTRY_STAPLES
│   ├── recommender.py          # TF-IDF + cosine + coverage scoring
│   ├── substitutions.py        # knowledge base substitusi (rule-based)
│   └── assistant.py            # prompt builder + call_llm + guardrails
├── scripts/
│   ├── clean_data.py           # data/raw/*.csv -> data/processed/recipes_clean.csv
│   ├── build_index.py          # fit TF-IDF, simpan ke models/
│   └── evaluate.py             # Precision@K / Recall@K dari test case
├── data/
│   ├── raw/                    # CSV asli Kaggle (JANGAN diubah)
│   └── processed/              # hasil cleaning
├── models/                     # artefak joblib (tfidf, matrix)
├── notebooks/                  # EDA & grafik untuk slide presentasi
├── docs/                       # bahan presentasi, hasil evaluasi
├── requirements.txt
├── .env.example
└── .gitignore                  # .env, models/, __pycache__/, data/processed/
```

## Aturan
- File di `data/raw/` bersifat read-only; semua transformasi menghasilkan file baru di `data/processed/`.
- Kamus (sinonim, satuan, pantry, substitusi) disimpan di `lexicon.py` / `substitutions.py`, bukan tersebar di kode lain.
- Konstanta tuning (α, β, K, threshold fuzzy) hanya didefinisikan di `config.py`.
- Grafik/angka untuk presentasi dihasilkan dari `notebooks/` atau `scripts/evaluate.py` agar bisa direproduksi.

---

# Recipify — Dataset

## Sumber
**Indonesian Food Recipes** — Canggih P Wibowo (Kaggle: `canggih/indonesian-food-recipes`), hasil scraping Cookpad Indonesia.
Dataset lengkap **8 kategori** dipakai untuk prototype.

| File (`data/raw/`) | Baris |
|---|---|
| dataset-ayam.csv | 1.916 |
| dataset-ikan.csv | 1.932 |
| dataset-kambing.csv | 1.896 |
| dataset-sapi.csv | 1.958 |
| dataset-tahu.csv | 1.985 |
| dataset-telur.csv | 1.974 |
| dataset-tempe.csv | 1.986 |
| dataset-udang.csv | 1.994 |
| **Total** | **15.641** (14.992 URL unik) |

## Skema (semua file sama)
| Kolom | Tipe | Keterangan |
|---|---|---|
| `Title` | str | Nama resep |
| `Ingredients` | str | Daftar bahan, **dipisah `--`**, teks bebas (contoh: `1 Ekor Ayam Kampung (potong 12)--2 Buah Jeruk Nipis--`) |
| `Steps` | str | Langkah memasak, **dipisah `--`** |
| `Loves` | int | Jumlah like Cookpad (median 6, max 939) |
| `URL` | str | Path relatif Cookpad (`/id/resep/...`) |

Saat digabung, tambahkan kolom `Category` dari nama file (`dataset-<category>.csv`) dan `id` integer unik.

## Statistik
- Median 12 bahan & 5 langkah per resep.
- 4.639 resep dengan `Loves >= 10`, 608 dengan `Loves >= 50`.
- Tidak ada nilai kosong di kelima kolom.

## Masalah Data → Aturan Cleaning (`scripts/clean_data.py`)
1. **Duplikat**: 649 URL ganda; 628 di antaranya muncul di >1 kategori (contoh: resep "tahu telor" ada di file tahu & telur) → `drop_duplicates("URL")`, simpan kemunculan pertama; `Category` digabung (`tahu|telur`).
2. **Tanpa judul**: 46 baris `[Notitle]` (cek case-insensitive) → hapus.
3. **Header bagian di Ingredients**: ±7.812 baris berakhiran `:` (`Bahan utama:`, `Bumbu halus:`) → buang item tersebut.
4. **Teks bebas**: hapus angka & pecahan (`1 1/2`, `½`), satuan (siung, sdm, sdt, buah, gr, kg, ml, lembar, batang, ruas, butir, ekor, ikat, gelas, secukupnya, …), isi kurung, dan kata keterangan (haluskan, iris, potong, sesuai selera, …).
5. **Data tipis**: buang resep dengan < 3 bahan valid atau < 2 langkah (±73 & ±284 resep).
6. **Emoji / non-ASCII**: ±1.400 baris bahan → strip.
7. **Salah kategori** (contoh: "yogurt homemade" di file kambing) → biarkan; `Category` hanya label, rekomendasi berbasis bahan.
8. Normalisasi sinonim/slang: `telor → telur` (234 resep di file telur hanya menulis "telor"), `baput/bawput → bawang putih`, `bamer → bawang merah`, `cabe → cabai`, `kecap → kecap manis` (kecuali "kecap asin"), dll.

Output: `data/processed/recipes_clean.csv` dengan kolom tambahan
`ingredients_clean` (list bahan ter-normalisasi, disimpan sebagai string dipisah `|`) dan `steps_list` (dipisah `|`).

## Cakupan & Batasan
Bahan umum anak kos tercakup baik (kecap 4.857 resep, telur/telor 4.124, tahu 2.870, tempe 2.397, udang 2.351, kentang 974, nasi 453, sosis 323), tetapi sayur (kangkung 80, bayam 59), mie instan (indomie 24), dessert, dan minuman sangat sedikit — sebutkan sebagai limitation.
