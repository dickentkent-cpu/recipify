"""Evaluasi rekomendasi dengan test case manual: Precision@K, Recall@K, dan Hit Rate@K.

Resep dianggap RELEVAN jika judulnya mengandung semua kata dari salah satu keyword
(contoh keyword "orek tempe" cocok dengan judul "Tempe Orek Basah").

Jalankan dari root project:  python scripts/evaluate.py
Hasil disimpan ke docs/evaluation_results.txt
"""

from __future__ import annotations

import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from recipify import config  # noqa: E402
from recipify.preprocessing import parse_user_input  # noqa: E402

# (input user, keyword judul yang dianggap relevan)
TEST_CASES: list[tuple[str, list[str]]] = [
    ("telur, nasi, kecap, bawang putih", ["nasi goreng", "nasgor", "nas gor", "fried rice"]),
    ("tempe, kecap, cabai", ["orek tempe", "tempe kecap", "oseng tempe", "tumis tempe"]),
    ("udang, bawang putih, mentega", ["udang mentega", "butter prawn", "garlic prawn", "udang bawang putih"]),
    ("tahu, telur, daun bawang", ["tahu telur"]),
    ("ayam, kecap, bawang putih, bawang merah", ["ayam kecap", "semur ayam"]),
    ("daging sapi, kecap, bawang merah, pala", ["semur"]),
    ("ayam, santan, kunyit, serai", ["opor", "kari", "kare", "gulai"]),
    ("daging kambing, kecap, bawang merah, merica", ["sate", "tongseng"]),
    ("ikan, kunyit, cabai, tomat, bawang merah", ["kuning", "pesmol", "woku"]),
    ("tahu, tepung terigu, bawang putih", ["tahu crispy", "tahu krispi", "tahu goreng tepung", "tahu tepung", "tahu walik"]),
]

_TITLE_SYNONYMS = {"telor": "telur", "cabe": "cabai", "sereh": "serai", "krispy": "krispi"}


def title_words(title: str) -> set[str]:
    words = re.findall(r"[a-z]+", title.lower())
    return {_TITLE_SYNONYMS.get(word, word) for word in words}


def is_relevant(title: str, keywords: list[str]) -> bool:
    words = title_words(title)
    return any(set(keyword.split()) <= words for keyword in keywords)


def run_evaluation(recommender, k: int = config.TOP_K) -> tuple[list[dict], dict]:
    """Jalankan semua test case. Mengembalikan (hasil per test case, rata-rata)."""
    titles = [str(t) for t in recommender.recipes["Title"]]
    rows: list[dict] = []
    for query, keywords in TEST_CASES:
        user_ingredients = parse_user_input(query, recommender.vocab)
        results = recommender.recommend(user_ingredients, k=k)
        hits = sum(is_relevant(r["title"], keywords) for r in results)
        n_relevant = sum(is_relevant(t, keywords) for t in titles)
        rows.append({
            "query": query,
            "parsed": user_ingredients,
            "keywords": keywords,
            "hits": hits,
            "n_relevant": n_relevant,
            "precision": hits / k,
            "recall": hits / n_relevant if n_relevant else 0.0,
            "hit": hits > 0,
            "top3": [r["title"] for r in results[:3]],
        })
    n = len(rows)
    summary = {
        "precision": sum(r["precision"] for r in rows) / n,
        "recall": sum(r["recall"] for r in rows) / n,
        "hit_rate": sum(r["hit"] for r in rows) / n,
    }
    return rows, summary


def format_report(rows: list[dict], summary: dict, k: int, n_recipes: int) -> str:
    lines = [
        "HASIL EVALUASI REKOMENDASI RECIPIFY",
        f"Dibuat      : {datetime.now():%Y-%m-%d %H:%M}",
        f"Jumlah resep: {n_recipes:,}",
        f"K           : {k}",
        f"Skor        : Final = {config.ALPHA} x Coverage + {config.BETA} x Cosine",
        "",
        "Definisi:",
        "- Relevan     : judul resep mengandung semua kata dari salah satu keyword test case",
        f"- Precision@{k}: jumlah resep relevan di Top-{k} / {k}",
        f"- Recall@{k}   : jumlah resep relevan di Top-{k} / total resep relevan di dataset",
        f"- Hit Rate@{k} : persentase test case yang punya minimal 1 resep relevan di Top-{k}",
        "",
        f"{'No':<3} {'Input':<45} {'Hits':>4} {'Relevan':>8} {'P@K':>6} {'R@K':>7}",
        "-" * 78,
    ]
    for i, r in enumerate(rows, 1):
        lines.append(
            f"{i:<3} {r['query'][:45]:<45} {r['hits']:>4} {r['n_relevant']:>8} "
            f"{r['precision']:>6.2f} {r['recall']:>7.3f}"
        )
    lines += [
        "-" * 78,
        f"Rata-rata Precision@{k}: {summary['precision']:.3f}",
        f"Rata-rata Recall@{k}   : {summary['recall']:.3f}",
        f"Hit Rate@{k}           : {summary['hit_rate']:.0%}",
        "",
        "Catatan: Recall@K wajar bernilai kecil karena satu jenis masakan bisa punya ratusan",
        f"resep relevan di dataset, sedangkan sistem hanya menampilkan {k} resep.",
        "",
        "Detail per test case (bahan terbaca -> 3 rekomendasi teratas):",
    ]
    for i, r in enumerate(rows, 1):
        lines.append(f"{i}. {r['query']}  ->  {', '.join(r['parsed'])}")
        lines.append(f"   keyword relevan: {', '.join(r['keywords'])}")
        for title in r["top3"]:
            lines.append(f"   - {title}")
    return "\n".join(lines) + "\n"


def main() -> None:
    from recipify.dataset import load_clean_recipes
    from recipify.recommender import load_recommender

    recommender = load_recommender(load_clean_recipes())
    rows, summary = run_evaluation(recommender)
    report = format_report(rows, summary, config.TOP_K, len(recommender.recipes))
    print(report)
    config.EVALUATION_RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    config.EVALUATION_RESULTS_PATH.write_text(report, encoding="utf-8")
    print(f"Disimpan ke: {config.EVALUATION_RESULTS_PATH.relative_to(config.ROOT_DIR)}")


if __name__ == "__main__":
    main()
