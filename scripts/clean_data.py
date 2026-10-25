"""Cleaning dataset: data/raw/*.csv -> data/processed/recipes_clean.csv

Jalankan dari root project:  python scripts/clean_data.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from recipify import config  # noqa: E402
from recipify.dataset import build_clean_dataset  # noqa: E402


def main() -> None:
    clean, stats = build_clean_dataset()
    print("=== Ringkasan Cleaning Dataset Recipify ===")
    print(f"Jumlah baris awal         : {stats['rows_initial']:>6,}")
    print(f"Duplikat URL dihapus      : {stats['duplicates_removed']:>6,}")
    print(f"Resep tanpa judul dihapus : {stats['notitle_removed']:>6,}")
    print(f"Resep tipis dihapus       : {stats['thin_removed']:>6,}  "
          f"(< {config.MIN_INGREDIENTS} bahan atau < {config.MIN_STEPS} langkah)")
    print(f"Jumlah akhir              : {stats['rows_final']:>6,}")
    vocab = {item for items in clean["ingredients_clean"] for item in items.split("|")}
    print(f"Bahan unik setelah normalisasi: {len(vocab):,}")
    print(f"Disimpan ke: {config.PROCESSED_DATA_PATH.relative_to(config.ROOT_DIR)}")


if __name__ == "__main__":
    main()
