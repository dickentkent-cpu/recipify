"""Konfigurasi terpusat Recipify: path, konstanta tuning, dan pengaturan LLM."""

from __future__ import annotations

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # python-dotenv opsional saat development
    load_dotenv = None

# --- Path (relatif terhadap root project) ---
ROOT_DIR: Path = Path(__file__).resolve().parent.parent
RAW_DATA_DIR: Path = ROOT_DIR / "data" / "raw"          # ganti ke ROOT_DIR / "dataset" jika perlu
RAW_FILE_PATTERN: str = "dataset-*.csv"
PROCESSED_DATA_PATH: Path = ROOT_DIR / "data" / "processed" / "recipes_clean.csv"
MODELS_DIR: Path = ROOT_DIR / "models"
INDEX_PATH: Path = MODELS_DIR / "tfidf_index.joblib"
DOCS_DIR: Path = ROOT_DIR / "docs"
EVALUATION_RESULTS_PATH: Path = DOCS_DIR / "evaluation_results.txt"
NUTRITION_DATA_PATH: Path = ROOT_DIR / "data" / "nutrition" / "tkpi_nutrients.csv"

COOKPAD_BASE_URL: str = "https://cookpad.com"

# --- Konstanta tuning ---
ALPHA: float = 0.6            # bobot Coverage
BETA: float = 0.4             # bobot Cosine Similarity
TOP_K: int = 10               # jumlah rekomendasi default
FUZZY_THRESHOLD: int = 85     # skor minimum RapidFuzz (0-100) untuk koreksi typo
FUZZY_MIN_DF: int = 2         # bahan harus muncul di >= n resep agar jadi target fuzzy matching
MAX_INGREDIENT_WORDS: int = 3  # nama bahan dipotong maksimal 3 kata
MAX_RAW_ITEM_WORDS: int = 10   # baris bahan > 10 kata dianggap kalimat catatan -> dibuang
MIN_INGREDIENTS: int = 3      # resep dengan bahan valid < 3 dibuang
MIN_STEPS: int = 2            # resep dengan langkah < 2 dibuang
MIN_MAIN_INGREDIENTS: int = 3  # resep dengan < 3 bahan utama (di luar pantry) tidak direkomendasikan

# --- Pencarian berdasarkan nama masakan ---
TITLE_CHAR_WEIGHT: float = 0.7   # bobot Cosine TF-IDF karakter n-gram (tahan typo)
TITLE_WORD_WEIGHT: float = 0.3   # bobot Word Coverage (kata query yang ada di judul, toleran typo)
TITLE_MIN_SCORE: float = 0.35    # skor di bawah ini dianggap tidak mirip (tidak ditampilkan)

# --- LLM ---
if load_dotenv is not None:
    load_dotenv(ROOT_DIR / ".env")

LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "gemini").strip().lower()
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "").strip()
LLM_MODEL: str = os.getenv("LLM_MODEL", "").strip()
DEFAULT_MODELS: dict[str, str] = {"gemini": "gemini-3.6-flash", "openai": "gpt-4o-mini"}
LLM_TIMEOUT_SECONDS: int = 30
CHAT_HISTORY_LIMIT: int = 10  # jumlah pesan terakhir yang dikirim ke LLM
