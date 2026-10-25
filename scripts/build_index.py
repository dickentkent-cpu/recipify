"""Fit TF-IDF dari data bersih dan simpan ke models/tfidf_index.joblib

Jalankan dari root project:  python scripts/build_index.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from recipify import config  # noqa: E402
from recipify.dataset import load_clean_recipes  # noqa: E402
from recipify.recommender import Recommender, save_index  # noqa: E402


def main() -> None:
    recipes = load_clean_recipes()
    recommender = Recommender(recipes)
    save_index(recommender)
    n_recipes, n_terms = recommender.matrix.shape
    print("=== TF-IDF Index ===")
    print(f"Jumlah resep (dokumen) : {n_recipes:,}")
    print(f"Jumlah bahan (fitur)   : {n_terms:,}")
    print(f"Disimpan ke: {config.INDEX_PATH.relative_to(config.ROOT_DIR)}")


if __name__ == "__main__":
    main()
