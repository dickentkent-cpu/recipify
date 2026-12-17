"""Evaluasi pencarian berdasarkan nama masakan: Precision@K, MRR, dan Hit Rate@K.

Setiap test case berisi query (termasuk typo & slang) dan keyword judul yang dianggap
relevan. Resep RELEVAN jika judulnya (setelah normalisasi) mengandung semua kata keyword.

Jalankan dari root project:  python scripts/evaluate_title_search.py
Hasil disimpan ke docs/evaluation_title_search.txt
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from recipify import config  # noqa: E402
from recipify.dataset import load_clean_recipes  # noqa: E402
from recipify.title_search import TitleSearch, normalize_title  # noqa: E402

OUTPUT_PATH = config.DOCS_DIR / "evaluation_title_search.txt"

# (query user, jenis query, keyword judul yang relevan)
TEST_CASES: list[tuple[str, str, list[str]]] = [
    ("nasi goreng", "normal", ["nasi goreng"]),
    ("ayam geprek", "normal", ["ayam geprek"]),
    ("opor ayam", "normal", ["opor ayam"]),
    ("rendang sapi", "normal", ["rendang sapi", "rendang daging"]),
    ("sate kambing", "normal", ["sate kambing"]),
    ("perkedel tahu", "normal", ["perkedel tahu"]),
    ("udang saus padang", "normal", ["udang saus padang"]),
    ("tempe mendoan", "normal", ["mendoan"]),
    ("pepes ikan", "normal", ["pepes ikan", "pepes"]),
    ("semur daging", "normal", ["semur daging", "semur sapi"]),
    ("nasgor", "slang", ["nasi goreng"]),
    ("telor balado", "slang", ["telur balado", "balado telur"]),
    ("sop ayam", "slang", ["sup ayam"]),
    ("tumis kangkung", "slang", ["oseng kangkung"]),
    ("tahu crispy", "slang", ["tahu krispi"]),
    ("nasi gorng", "typo", ["nasi goreng"]),
    ("ayam gepre", "typo", ["ayam geprek"]),
    ("rendng", "typo", ["rendang"]),
    ("perkdel kentang", "typo", ["perkedel kentang"]),
    ("udang asam manus", "typo", ["udang asam manis"]),
]


def is_relevant(title: str, keywords: list[str]) -> bool:
    words = set(normalize_title(title).split())
    return any(set(normalize_title(keyword).split()) <= words for keyword in keywords)


def baseline_search(search: TitleSearch, query: str, k: int) -> list[dict]:
    """Pembanding: pencarian teks biasa (judul mengandung query persis), urut Loves."""
    needle = query.lower().strip()
    rows = search.recipes
    matches = [i for i, title in enumerate(rows["Title"]) if needle in str(title).lower()]
    matches.sort(key=lambda i: search.loves[i], reverse=True)
    return [{"title": str(rows["Title"].iloc[i])} for i in matches[:k]]


def score_results(results: list[dict], keywords: list[str], k: int) -> tuple[float, float, int]:
    """(Precision@K, Reciprocal Rank, Hit) untuk satu query."""
    flags = [is_relevant(r["title"], keywords) for r in results]
    rank = next((i + 1 for i, flag in enumerate(flags) if flag), None)
    return sum(flags) / k, (1 / rank if rank else 0.0), int(any(flags))


def main(k: int = config.TOP_K) -> None:
    search = TitleSearch(load_clean_recipes())
    lines = [
        "HASIL EVALUASI PENCARIAN NAMA MASAKAN RECIPIFY",
        f"Dibuat      : {datetime.now():%Y-%m-%d %H:%M}",
        f"Jumlah resep: {len(search.titles):,}",
        f"K           : {k}",
        f"Skor        : {config.TITLE_CHAR_WEIGHT} x Cosine(char n-gram) + "
        f"{config.TITLE_WORD_WEIGHT} x Word Coverage",
        "",
        "Definisi:",
        "- Precision@K : resep relevan di Top-K / K",
        "- MRR         : rata-rata 1 / peringkat resep relevan pertama",
        "- Hit Rate@K  : persentase query dengan minimal 1 resep relevan di Top-K",
        "",
        "Pembanding (baseline): pencarian teks biasa, judul harus mengandung query persis.",
        "",
        f"{'No':<4}{'Query':<20}{'Jenis':<8}{'P@K':>6}{'RR':>6}{'Base P@K':>10}  Teratas (Recipify)",
        "-" * 90,
    ]
    by_type: dict[str, dict[str, list[tuple[float, float, int]]]] = {}
    for number, (query, kind, keywords) in enumerate(TEST_CASES, 1):
        results = search.search(query, k=k)
        ours = score_results(results, keywords, k)
        base = score_results(baseline_search(search, query, k), keywords, k)
        group = by_type.setdefault(kind, {"ours": [], "base": []})
        group["ours"].append(ours)
        group["base"].append(base)
        top = results[0]["title"][:30] if results else "-"
        lines.append(f"{number:<4}{query:<20}{kind:<8}{ours[0]:>6.2f}{ours[1]:>6.2f}{base[0]:>10.2f}  {top}")

    def averages(rows: list[tuple[float, float, int]]) -> str:
        n = len(rows)
        return (f"{sum(r[0] for r in rows) / n:>7.2f}{sum(r[1] for r in rows) / n:>6.2f}"
                f"{sum(r[2] for r in rows) / n:>6.0%}")

    lines += [
        "-" * 90, "",
        f"{'':<12}{'---- Recipify ----':>21}   {'---- Baseline ----':>20}",
        f"{'Jenis':<9}{'n':>3}{'P@K':>7}{'MRR':>6}{'Hit':>6}   {'P@K':>7}{'MRR':>6}{'Hit':>6}",
    ]
    all_ours = [row for group in by_type.values() for row in group["ours"]]
    all_base = [row for group in by_type.values() for row in group["base"]]
    for kind, ours_rows, base_rows in [
        *((kind, g["ours"], g["base"]) for kind, g in by_type.items()),
        ("SEMUA", all_ours, all_base),
    ]:
        lines.append(f"{kind:<9}{len(ours_rows):>3}{averages(ours_rows)}   {averages(base_rows)}")

    report = "\n".join(lines)
    print(report)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(report + "\n", encoding="utf-8")
    print(f"\nDisimpan ke: {OUTPUT_PATH.relative_to(config.ROOT_DIR)}")


if __name__ == "__main__":
    main()
