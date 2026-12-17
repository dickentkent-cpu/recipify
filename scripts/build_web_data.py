"""Bangun data demo website dari dataset lengkap (14.684 resep).

Jalankan dari root repo, setelah scripts/clean_data.py:
    python scripts/build_web_data.py            # output ke website/data/
    python scripts/build_web_data.py <folder>   # output ke folder lain

Output:
  index.json         dimuat saat halaman dibuka: judul, kategori, loves, bahan utama,
                     ringkasan gizi TKPI, IDF bahan, kosakata fuzzy, IDF n-gram judul.
  detail-<kat>.json  dimuat saat dibutuhkan: bahan mentah, langkah, rincian gizi per bahan.

Semua angka dihitung dengan kode yang sama dengan aplikasi (recommender.py,
title_search.py, nutrition.py), jadi hasil demo di browser sama dengan aplikasi.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd  # noqa: E402

from recipify import config  # noqa: E402
from recipify.nutrition import NUTRIENTS, analyze_ingredients  # noqa: E402
from recipify.recommender import Recommender  # noqa: E402
from recipify.title_search import TitleSearch  # noqa: E402

CATEGORIES = ["ayam", "ikan", "kambing", "sapi", "tahu", "telur", "tempe", "udang"]
CONFIDENCE = ["tinggi", "sedang", "rendah"]


def write_json(obj, path: Path) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else config.ROOT_DIR / "website" / "data"
    out.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(config.PROCESSED_DATA_PATH)
    rec = Recommender(df)
    titles = TitleSearch(df)

    # Bahan: kosakata TF-IDF + bobot IDF (sama dengan recommender.py).
    terms = sorted(rec.term_index, key=rec.term_index.get)
    term_id = {term: i for i, term in enumerate(terms)}
    idf = [round(float(rec.idf[rec.term_index[t]]), 6) for t in terms]

    # Judul: IDF n-gram huruf (char_wb 3-5, sama dengan title_search.py).
    vec = titles.vectorizer
    title_idf = {gram: round(float(vec.idf_[i]), 5) for gram, i in vec.vocabulary_.items()}

    rows = []
    detail: dict[str, dict[int, list]] = defaultdict(dict)
    confidence = Counter()
    for i, row in df.reset_index(drop=True).iterrows():
        recipe_id = int(row["id"])
        raw = [s.strip() for s in str(row["Ingredients"]).split("--") if s.strip()]
        steps = [" ".join(s.split()) for s in str(row["steps_list"]).split("|") if s.strip()]
        nutrition = analyze_ingredients(raw)
        confidence[nutrition.confidence] += 1
        cats = str(row["Category"]).split("|")
        rows.append([
            recipe_id,
            str(row["Title"]),
            [CATEGORIES.index(c) for c in cats],
            int(row["Loves"]),
            [term_id.get(m, m) for m in rec.main_ingredients[i]],
            nutrition.servings,
            CONFIDENCE.index(nutrition.confidence),
            round(nutrition.matched_ratio, 2),
            round(nutrition.quantity_ratio, 2),
            [round(nutrition.total[k], 1) for k in NUTRIENTS],
        ])
        items = [
            [it.raw, it.name, round(it.grams), round(it.nutrients.get("energi_kkal", 0.0), 1), it.tkpi_name or ""]
            for it in nutrition.items
        ]
        detail[cats[0]][recipe_id] = [raw, steps, items]

    write_json({
        "cats": CATEGORIES,
        "terms": terms,
        "idf": idf,
        "fuzzy_vocab": sorted(rec.vocab),
        "title_idf": title_idf,
        "nut_keys": list(NUTRIENTS),
        "conf": CONFIDENCE,
        "recipes": rows,
    }, out / "index.json")
    for category, recipes in detail.items():
        write_json(recipes, out / f"detail-{category}.json")

    print(f"{len(rows)} resep · {len(terms)} bahan · keyakinan gizi {dict(confidence)}")
    for path in sorted(out.glob("*.json")):
        print(f"  {path.name:<22} {path.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
