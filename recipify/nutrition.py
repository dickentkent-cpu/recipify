"""Estimasi gizi per resep berdasarkan TKPI (Tabel Komposisi Pangan Indonesia).

Langkah:
1. Setiap baris bahan mentah ("2 butir telur", "1/2 kg ayam") dipecah jadi
   jumlah + satuan + nama bahan (nama dinormalisasi dengan preprocessing.py).
2. Jumlah & satuan dikonversi ke gram (kamus di nutrition_lexicon.py).
3. Nama bahan dipetakan ke kode TKPI, lalu gizi = gram / 100 x nilai TKPI per 100 g.
4. Total dibagi perkiraan jumlah porsi.

Hasilnya PERKIRAAN: resep Cookpad sering menulis "secukupnya", dan dataset tidak
mencantumkan jumlah porsi. Karena itu setiap hasil disertai tingkat keyakinan.
"""

from __future__ import annotations

import csv
import re
import unicodedata
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from recipify import config
from recipify.nutrition_lexicon import (
    COUNT_UNITS,
    DAILY_VALUES,
    DEFAULT_GRAMS,
    FALLBACK_GRAMS,
    FRYING_OIL_GRAMS,
    FRYING_WORDS,
    GRAMS_PER_SERVING,
    INGREDIENT_UNIT_GRAMS,
    MAX_ITEM_GRAMS,
    MAX_SERVINGS,
    MIN_SERVINGS,
    NUTRITION_IGNORE,
    PIECE_GRAMS,
    TKPI_CODES,
    UNIT_ALIASES,
    UNIT_GRAMS,
    WORD_NUMBERS,
)
from recipify.preprocessing import normalize_ingredient, split_ingredient_item

NUTRIENTS: tuple[str, ...] = (
    "energi_kkal", "protein_g", "lemak_g", "karbohidrat_g", "serat_g",
    "kalsium_mg", "besi_mg", "natrium_mg",
)
# Bahan cair/lemak tidak ikut dihitung sebagai "berat makanan" saat menebak jumlah porsi.
_NON_SOLID_PREFIXES: tuple[str, ...] = ("air", "minyak", "santan", "kaldu", "susu", "kecap", "saus")

_FRACTION_CHARS = {"½": " 1/2", "¼": " 1/4", "¾": " 3/4", "⅓": " 1/3", "⅔": " 2/3"}
_QTY_RE = re.compile(r"(\d+(?:[.,]\d+)?)(?:\s+(\d+)\s*/\s*(\d+)|\s*/\s*(\d+))?")
_UNIT_KEYS = sorted(set(UNIT_GRAMS) | COUNT_UNITS | set(UNIT_ALIASES), key=len, reverse=True)
_UNIT_RE = re.compile(r"\b(" + "|".join(map(re.escape, _UNIT_KEYS)) + r")\b")


@dataclass
class IngredientNutrition:
    """Gizi satu bahan dalam resep."""

    raw: str
    name: str
    grams: float
    tkpi_name: str | None
    quantity_known: bool
    nutrients: dict[str, float] = field(default_factory=dict)


@dataclass
class RecipeNutrition:
    """Ringkasan gizi satu resep."""

    total: dict[str, float]
    servings: int
    items: list[IngredientNutrition]
    matched_ratio: float      # porsi bahan (per jumlah bahan) yang ketemu di TKPI
    quantity_ratio: float     # porsi bahan yang jumlahnya tertulis jelas

    def per_serving(self, servings: int | None = None) -> dict[str, float]:
        n = max(1, servings or self.servings)
        return {key: value / n for key, value in self.total.items()}

    def daily_percent(self, servings: int | None = None) -> dict[str, float]:
        """Persen Acuan Label Gizi (ALG BPOM) per porsi."""
        per = self.per_serving(servings)
        return {key: per[key] / ref * 100 for key, ref in DAILY_VALUES.items()}

    @property
    def confidence(self) -> str:
        """Tingkat keyakinan estimasi: tinggi / sedang / rendah."""
        score = 0.5 * self.matched_ratio + 0.5 * self.quantity_ratio
        if score >= 0.75:
            return "tinggi"
        if score >= 0.5:
            return "sedang"
        return "rendah"


@lru_cache(maxsize=1)
def load_tkpi(path: Path = config.NUTRITION_DATA_PATH) -> dict[str, dict]:
    """Baca tabel gizi TKPI per 100 g: kode -> {nama_tkpi, energi_kkal, ...}."""
    if not path.exists():
        raise FileNotFoundError(f"{path} belum ada. Jalankan: python scripts/fetch_tkpi.py")
    table: dict[str, dict] = {}
    with path.open(encoding="utf-8") as file:
        for row in csv.DictReader(file):
            values = {key: float(row[key] or 0) for key in NUTRIENTS}
            table[row["kode"]] = {"nama_tkpi": row["nama_tkpi"], **values}
    return table


def lookup_tkpi_code(name: str) -> str | None:
    """Cari kode TKPI: nama persis, lalu kunci terpanjang yang menjadi awalan nama."""
    if name in TKPI_CODES:
        return TKPI_CODES[name]
    words = name.split()
    for length in range(len(words) - 1, 0, -1):
        prefix = " ".join(words[:length])
        if prefix in TKPI_CODES:
            return TKPI_CODES[prefix]
    return None


def _lookup(table: dict[str, float], name: str) -> float | None:
    """Ambil nilai kamus berdasarkan nama persis atau awalan terpanjang."""
    words = name.split()
    for length in range(len(words), 0, -1):
        key = " ".join(words[:length])
        if key in table:
            return table[key]
    return None


def normalize_numbers(text: str) -> str:
    """Ubah pecahan jadi desimal sebelum baris bahan dipecah di "/" dan ",".

    "1 1/2 sdm" -> "1.5 sdm", "1/2kg" -> "0.5 kg", "1,5 ons" -> "1.5 ons".
    """
    for char, replacement in _FRACTION_CHARS.items():
        text = text.replace(char, replacement)
    text = unicodedata.normalize("NFKC", text)

    def mixed(match: re.Match) -> str:
        whole, num, den = (float(g) for g in match.groups())
        return f"{whole + num / den:g}" if den else match.group(0)

    def simple(match: re.Match) -> str:
        num, den = (float(g) for g in match.groups())
        return f"{num / den:g}" if den else match.group(0)

    text = re.sub(r"(\d+)\s+(\d+)\s*/\s*(\d+)", mixed, text)
    text = re.sub(r"(\d+)\s*/\s*(\d+)", simple, text)
    text = re.sub(r"(\d+),(\d+)", r"\1.\2", text)
    return re.sub(r"(\d)([a-zA-Z])", r"\1 \2", text)  # "500gr" -> "500 gr"


def parse_quantity(text: str) -> tuple[float | None, str | None]:
    """Ambil jumlah & satuan dari teks bahan. "1 1/2 sdm kecap" -> (1.5, "sdm")."""
    text = normalize_numbers(text).lower()

    quantity: float | None = None
    match = _QTY_RE.search(text)
    if match:
        whole, num, den, den_only = match.groups()
        value = float(whole.replace(",", "."))
        if num and den and float(den):
            value += float(num) / float(den)          # "1 1/2"
        elif den_only and float(den_only):
            value /= float(den_only)                  # "1/2"
        quantity = value
    else:
        for word, value in WORD_NUMBERS.items():
            if re.search(rf"\b{word}\b", text):
                quantity = value
                break

    unit_match = _UNIT_RE.search(text)
    unit = UNIT_ALIASES.get(unit_match.group(1), unit_match.group(1)) if unit_match else None
    if unit is None:  # satuan menempel pada kata bilangan: "seruas", "sebungkus"
        for word in ("ruas", "bungkus", "ikat", "genggam", "gelas", "cangkir", "potong", "butir", "buah", "ekor"):
            if re.search(rf"\bse{word}\b", text):
                unit = word
                break
    return quantity, unit


def estimate_grams(name: str, raw: str) -> tuple[float, bool]:
    """Perkirakan berat (gram) satu bahan. Return (gram, jumlah_tertulis_jelas)."""
    quantity, unit = parse_quantity(raw)
    known = quantity is not None

    if unit and (per_unit := _lookup_pair(name, unit)) is not None:
        grams = (quantity or 1) * per_unit
    elif unit in COUNT_UNITS or (unit is None and quantity is not None):
        piece = _lookup(PIECE_GRAMS, name)
        grams = (quantity or 1) * (piece if piece is not None else FALLBACK_GRAMS * 5)
        known = known and piece is not None
    elif unit in UNIT_GRAMS:
        grams = (quantity or 1) * UNIT_GRAMS[unit]
    else:
        default = _lookup(DEFAULT_GRAMS, name)
        grams = default if default is not None else FALLBACK_GRAMS
        known = False

    if name.startswith("minyak") and any(word in raw.lower() for word in FRYING_WORDS):
        grams = min(grams, FRYING_OIL_GRAMS)  # minyak goreng hanya sebagian yang terserap
    return min(grams, MAX_ITEM_GRAMS), known


def _lookup_pair(name: str, unit: str) -> float | None:
    words = name.split()
    for length in range(len(words), 0, -1):
        key = (" ".join(words[:length]), unit)
        if key in INGREDIENT_UNIT_GRAMS:
            return INGREDIENT_UNIT_GRAMS[key]
    return None


def estimate_servings(items: list[IngredientNutrition]) -> int:
    """Perkiraan jumlah porsi dari total berat bahan padat (dataset tidak punya info porsi)."""
    solid = sum(
        item.grams for item in items
        if item.tkpi_name and not item.name.startswith(_NON_SOLID_PREFIXES)
    )
    servings = round(solid / GRAMS_PER_SERVING)
    return int(min(max(servings, MIN_SERVINGS), MAX_SERVINGS))


def analyze_ingredients(ingredients_raw: list[str] | tuple[str, ...]) -> RecipeNutrition:
    """Hitung estimasi gizi dari daftar bahan mentah resep (kolom Ingredients dipisah "--")."""
    tkpi = load_tkpi()
    items: list[IngredientNutrition] = []
    seen: set[str] = set()
    for line in ingredients_raw:
        if not line.strip() or line.strip().endswith(":"):
            continue
        for part in split_ingredient_item(normalize_numbers(line)):
            name = normalize_ingredient(part)
            if not name or name in seen or name in NUTRITION_IGNORE:
                continue
            seen.add(name)
            grams, known = estimate_grams(name, part)
            code = lookup_tkpi_code(name)
            row = tkpi.get(code) if code else None
            nutrients = {key: grams / 100 * row[key] for key in NUTRIENTS} if row else {}
            items.append(IngredientNutrition(
                raw=part.strip(), name=name, grams=grams,
                tkpi_name=row["nama_tkpi"] if row else None,
                quantity_known=known, nutrients=nutrients,
            ))

    total = {key: sum(item.nutrients.get(key, 0.0) for item in items) for key in NUTRIENTS}
    n = len(items) or 1
    return RecipeNutrition(
        total=total,
        servings=estimate_servings(items),
        items=items,
        matched_ratio=sum(1 for item in items if item.tkpi_name) / n,
        quantity_ratio=sum(1 for item in items if item.quantity_known) / n,
    )


@lru_cache(maxsize=4096)
def analyze_recipe(ingredients_raw: tuple[str, ...]) -> RecipeNutrition:
    """Versi ber-cache dari analyze_ingredients (argumen tuple agar bisa di-hash)."""
    return analyze_ingredients(ingredients_raw)
