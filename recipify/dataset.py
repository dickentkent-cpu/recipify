"""Load & cleaning dataset resep (data/raw/*.csv -> data/processed/recipes_clean.csv)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from recipify import config
from recipify.preprocessing import parse_ingredients, parse_steps

RAW_COLUMNS = ["Title", "Ingredients", "Steps", "Loves", "URL"]


def load_raw_recipes(raw_dir: Path = config.RAW_DATA_DIR) -> pd.DataFrame:
    """Gabungkan semua file dataset-<kategori>.csv dan tambahkan kolom Category."""
    files = sorted(raw_dir.glob(config.RAW_FILE_PATTERN))
    if not files:
        raise FileNotFoundError(
            f"Tidak ada file {config.RAW_FILE_PATTERN} di {raw_dir}. "
            "Letakkan 8 CSV dataset Kaggle di folder tersebut."
        )
    frames = []
    for path in files:
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)[RAW_COLUMNS]
        frame["Category"] = path.stem.replace("dataset-", "")
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def clean_recipes(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Bersihkan data mentah. Mengembalikan (DataFrame bersih, statistik cleaning)."""
    stats: dict[str, int] = {"rows_initial": len(raw)}
    df = raw.copy()
    df["URL"] = df["URL"].str.strip()

    # 1. Duplikat URL: simpan kemunculan pertama, gabungkan kategori ("tahu|telur").
    categories = df.groupby("URL", sort=False)["Category"].agg(
        lambda cats: "|".join(dict.fromkeys(cats))
    )
    df = df.drop_duplicates("URL", keep="first").copy()
    df["Category"] = df["URL"].map(categories)
    stats["duplicates_removed"] = stats["rows_initial"] - len(df)

    # 2. Resep tanpa judul.
    no_title = df["Title"].str.strip().str.lower().isin(["[notitle]", ""])
    df = df[~no_title].copy()
    stats["notitle_removed"] = int(no_title.sum())

    # 3-5. Normalisasi bahan & pecah langkah.
    df["ingredients_list"] = df["Ingredients"].map(parse_ingredients)
    df["steps_items"] = df["Steps"].map(parse_steps)

    # 6. Resep dengan data terlalu tipis.
    thin = (df["ingredients_list"].str.len() < config.MIN_INGREDIENTS) | (
        df["steps_items"].str.len() < config.MIN_STEPS
    )
    df = df[~thin].copy()
    stats["thin_removed"] = int(thin.sum())

    df["Loves"] = pd.to_numeric(df["Loves"], errors="coerce").fillna(0).astype(int)
    df["URL"] = config.COOKPAD_BASE_URL + df["URL"]
    df["Title"] = df["Title"].str.strip()
    df["ingredients_clean"] = df["ingredients_list"].map("|".join)
    df["steps_list"] = df["steps_items"].map(
        lambda steps: "|".join(step.replace("|", "/") for step in steps)
    )

    df = df.reset_index(drop=True)
    df.insert(0, "id", range(len(df)))
    stats["rows_final"] = len(df)

    columns = ["id", "Title", "Category", "Loves", "URL", "Ingredients", "Steps",
               "ingredients_clean", "steps_list"]
    return df[columns], stats


def build_clean_dataset(
    raw_dir: Path = config.RAW_DATA_DIR,
    output_path: Path = config.PROCESSED_DATA_PATH,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Jalankan cleaning penuh dan simpan hasilnya ke CSV."""
    clean, stats = clean_recipes(load_raw_recipes(raw_dir))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(output_path, index=False)
    return clean, stats


def _source_mtime() -> float:
    """Waktu modifikasi terakhir file kamus & aturan cleaning."""
    package_dir = Path(__file__).resolve().parent
    return max((package_dir / name).stat().st_mtime
               for name in ("lexicon.py", "preprocessing.py", "dataset.py"))


def load_clean_recipes(
    path: Path = config.PROCESSED_DATA_PATH, auto_build: bool = True
) -> pd.DataFrame:
    """Baca data bersih. Jika belum ada / lebih lama dari kode kamus, cleaning dijalankan ulang."""
    if not path.exists() or (auto_build and path.stat().st_mtime < _source_mtime()):
        if not auto_build:
            raise FileNotFoundError(f"{path} belum ada. Jalankan: python scripts/clean_data.py")
        build_clean_dataset(output_path=path)
    return pd.read_csv(path, dtype={"ingredients_clean": str, "steps_list": str}, keep_default_na=False)
