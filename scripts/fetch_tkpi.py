"""Ambil nilai gizi TKPI (per 100 g) dari panganku.org untuk bahan yang dipakai Recipify.

Hanya kode yang ada di recipify/nutrition_lexicon.py (TKPI_CODES) yang diambil.
Hasil: data/nutrition/tkpi_nutrients.csv  (sudah ikut di-commit, jadi script ini
hanya perlu dijalankan ulang kalau kamus TKPI_CODES diubah).

Jalankan dari root project:  python scripts/fetch_tkpi.py
"""

from __future__ import annotations

import csv
import html
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from recipify import config  # noqa: E402
from recipify.nutrition_lexicon import TKPI_CODES  # noqa: E402

VIEW_URL = "https://www.panganku.org/id-ID/view"
HEADERS = {"User-Agent": "Mozilla/5.0 (Recipify student project)"}
DELAY_SECONDS = 0.5  # jeda antar request agar tidak membebani server

# Label di halaman TKPI -> nama kolom CSV.
FIELDS: dict[str, str] = {
    "Air (WATER)": "air_g",
    "Energi (ENERC)": "energi_kkal",
    "Total Protein (PROT)": "protein_g",
    "Lemak (FATCE)": "lemak_g",
    "Karbohidrat (CHOCDF)": "karbohidrat_g",
    "Serat (FIBTG)": "serat_g",
    "Kalsium (CA)": "kalsium_mg",
    "Besi (FE)": "besi_mg",
    "Natrium (NA)": "natrium_mg",
}
COLUMNS = ["kode", "nama_tkpi", *FIELDS.values()]


def fetch_item(code: str) -> dict[str, str]:
    """Ambil satu bahan TKPI dan kembalikan nilai gizinya per 100 g."""
    body = urllib.parse.urlencode({"haha": code}).encode()
    request = urllib.request.Request(VIEW_URL, data=body, headers=HEADERS)
    page = urllib.request.urlopen(request, timeout=60).read().decode("utf-8", "ignore")
    text = re.sub(r"<[^>]+>", " ", page)
    text = re.sub(r"\s+", " ", html.unescape(text))

    name = re.search(r"Nama\s*:\s*(.+?)\s+Nama Latin", text)
    row = {"kode": code, "nama_tkpi": name.group(1).strip() if name else ""}
    for label, column in FIELDS.items():
        # Halaman menulis "Energi (<i>ENERC</i>)", jadi spasi di sekitar kurung bisa bervariasi.
        tokens = label.replace("(", " ( ").replace(")", " ) ").split()
        pattern = r"\s*".join(map(re.escape, tokens)) + r"\s*:\s*([\d.,]+)"
        match = re.search(pattern, text)
        row[column] = match.group(1).replace(",", "") if match else ""
    return row


def load_existing() -> dict[str, dict[str, str]]:
    """Baris yang sudah pernah diambil (agar tidak request ulang)."""
    if not config.NUTRITION_DATA_PATH.exists():
        return {}
    with config.NUTRITION_DATA_PATH.open(encoding="utf-8") as file:
        return {row["kode"]: row for row in csv.DictReader(file) if row.get("energi_kkal")}


def main() -> None:
    """Ambil kode TKPI yang belum ada. Tambahkan --all untuk mengambil ulang semuanya."""
    codes = sorted(set(TKPI_CODES.values()))
    existing = {} if "--all" in sys.argv else load_existing()
    todo = [code for code in codes if code not in existing]
    rows = [existing[code] for code in codes if code in existing]
    print(f"{len(codes)} kode TKPI dipakai, {len(todo)} perlu diambil.")
    for index, code in enumerate(todo, 1):
        row = fetch_item(code)
        rows.append(row)
        print(f"[{index:>3}/{len(todo)}] {code}  {row['nama_tkpi']}  {row['energi_kkal']} kkal")
        time.sleep(DELAY_SECONDS)
    rows.sort(key=lambda row: row["kode"])

    config.NUTRITION_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with config.NUTRITION_DATA_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    missing = [row["kode"] for row in rows if not row["energi_kkal"]]
    print(f"Disimpan {len(rows)} bahan ke {config.NUTRITION_DATA_PATH.relative_to(config.ROOT_DIR)}")
    if missing:
        print(f"PERINGATAN: nilai energi kosong untuk {missing}")


if __name__ == "__main__":
    main()
