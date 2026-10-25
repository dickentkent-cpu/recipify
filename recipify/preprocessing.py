"""NLP sederhana untuk normalisasi bahan (dataset & input user).

Contoh: "2 siung baput (haluskan)" -> "bawang putih".
Modul ini hanya memakai library standar (+ RapidFuzz untuk fuzzy matching).
"""

from __future__ import annotations

import re
import unicodedata

from recipify import config
from recipify.lexicon import (
    CLAUSE_BREAKERS,
    DROP_PHRASES,
    EXACT_SYNONYMS,
    FRAGMENT_WORDS,
    KECAP_TYPES,
    PREFIX_WORDS,
    STOPWORDS,
    SYNONYMS,
    UNIT_PHRASES,
    UNITS,
)

try:
    from rapidfuzz import fuzz, process

    _HAS_RAPIDFUZZ = True
except ImportError:  # fallback: difflib (lebih lambat, hasil mirip)
    import difflib

    _HAS_RAPIDFUZZ = False

# --- Regex yang dipakai berulang (dikompilasi sekali) ---
_PARENS_RE = re.compile(r"\([^)]*\)|\[[^\]]*\]|\([^)]*$")
_ITEM_SPLIT_RE = re.compile(r"[,/;&+]|\bdan\b|\batau\b|\bdg\b")
_NUMBER_RE = re.compile(r"\d+(?:[.,/]\d+)?")
_NON_ALPHA_RE = re.compile(r"[^a-z\s]")
_SPACES_RE = re.compile(r"\s+")
_UNIT_PHRASE_RE = re.compile(r"\b(?:" + "|".join(map(re.escape, UNIT_PHRASES)) + r")\b")
_CLAUSE_RE = re.compile(r"\b(?:" + "|".join(map(re.escape, CLAUSE_BREAKERS)) + r")\b.*$")
_SYNONYM_KEYS = sorted(SYNONYMS, key=len, reverse=True)
_SYNONYM_RE = re.compile(r"\b(?:" + "|".join(map(re.escape, _SYNONYM_KEYS)) + r")\b")
_PREFIX_RES = [
    (re.compile(rf"(?<!{prefix} )\b{word}\b"), f"{prefix} {word}")
    for word, prefix in PREFIX_WORDS.items()
]
_KECAP_RE = re.compile(r"\bkecap\b(?!\s+(?:" + "|".join(KECAP_TYPES) + r")\b)")


def _to_ascii(text: str) -> str:
    """Ubah pecahan unicode (½) jadi spasi, lalu buang emoji / karakter non-ASCII."""
    text = unicodedata.normalize("NFKD", text)
    return text.encode("ascii", "ignore").decode("ascii")


def apply_synonyms(text: str) -> str:
    """Terapkan kamus sinonim/slang sampai stabil (maks 3 putaran)."""
    for _ in range(3):
        new_text = _SYNONYM_RE.sub(lambda m: SYNONYMS[m.group(0)], text)
        for pattern, replacement in _PREFIX_RES:
            new_text = pattern.sub(replacement, new_text)
        new_text = _KECAP_RE.sub("kecap manis", new_text)
        new_text = _SPACES_RE.sub(" ", new_text).strip()
        if new_text == text:
            break
        text = new_text
    return EXACT_SYNONYMS.get(text, text)


def normalize_ingredient(text: str) -> str | None:
    """Normalisasi satu bahan. Header ("Bumbu halus:") atau teks kosong -> None.

    "2 siung bawang putih (haluskan)" -> "bawang putih"
    """
    if not text or not text.strip():
        return None
    if text.strip().endswith(":"):
        return None

    t = _to_ascii(text.lower())
    t = _PARENS_RE.sub(" ", t)
    t = _UNIT_PHRASE_RE.sub(" ", t)
    t = _CLAUSE_RE.sub(" ", t)
    t = _NUMBER_RE.sub(" ", t)
    t = _NON_ALPHA_RE.sub(" ", t)

    tokens = [
        tok for tok in t.split()
        if len(tok) > 1 and tok not in UNITS and tok not in STOPWORDS
    ]
    if not tokens:
        return None

    result = apply_synonyms(" ".join(tokens))
    words = list(dict.fromkeys(result.split()))  # hapus kata berulang ("tempe tempe")
    result = " ".join(words[: config.MAX_INGREDIENT_WORDS])
    if not result or result in DROP_PHRASES or result in FRAGMENT_WORDS:
        return None
    return result


def split_ingredient_item(item: str) -> list[str]:
    """Pecah satu baris bahan yang berisi beberapa bahan.

    "secukupnya garam, merica dan gula" -> ["secukupnya garam", "merica", "gula"]
    Baris yang terlalu panjang (kalimat catatan, bukan bahan) dibuang.
    """
    item = _PARENS_RE.sub(" ", item.lower())
    if len(item.split()) > config.MAX_RAW_ITEM_WORDS:
        return []
    return [part for part in _ITEM_SPLIT_RE.split(item) if part.strip()]


def parse_ingredients(raw: str) -> list[str]:
    """Pecah string bahan dataset (dipisah "--"), normalisasi, dan hapus duplikat."""
    results: list[str] = []
    seen: set[str] = set()
    for item in str(raw).split("--"):
        if not item.strip() or item.strip().endswith(":"):
            continue  # kosong atau header bagian
        for part in split_ingredient_item(item):
            name = normalize_ingredient(part)
            if name and name not in seen:
                seen.add(name)
                results.append(name)
    return results


def parse_steps(raw: str) -> list[str]:
    """Pecah string langkah (dipisah "--") menjadi list langkah yang tidak kosong."""
    return [step.strip() for step in str(raw).split("--") if step.strip()]


def _fuzzy_match(name: str, vocab: set[str] | list[str]) -> str | None:
    """Cari bahan paling mirip di vocab (Levenshtein ratio >= FUZZY_THRESHOLD)."""
    if not vocab:
        return None
    choices = sorted(vocab)  # urutan tetap agar hasil seri selalu sama (reproducible)
    if _HAS_RAPIDFUZZ:
        best = process.extractOne(
            name, choices, scorer=fuzz.ratio, score_cutoff=config.FUZZY_THRESHOLD
        )
        return best[0] if best else None
    matches = difflib.get_close_matches(name, choices, n=1, cutoff=config.FUZZY_THRESHOLD / 100)
    return matches[0] if matches else None


def explain_user_input(text: str, vocab: set[str]) -> list[dict]:
    """Proses input user dan catat cara tiap bahan dikenali (untuk ditampilkan di UI).

    Setiap dict: input, result (None jika tidak dikenali), method
    ("exact" | "normalized" | "fuzzy" | "unknown").
    """
    explanations: list[dict] = []
    seen: set[str] = set()
    for raw in re.split(r"[,;\n]", text or ""):
        raw = raw.strip()
        if not raw:
            continue
        normalized = normalize_ingredient(raw)
        if normalized is None:
            explanations.append({"input": raw, "result": None, "method": "unknown"})
            continue

        if normalized in vocab:
            result = normalized
            method = "exact" if normalized == raw.lower() else "normalized"
        else:
            fuzzy = _fuzzy_match(normalized, vocab)
            result, method = (fuzzy, "fuzzy") if fuzzy else (normalized, "unknown")

        if result in seen:
            continue
        seen.add(result)
        explanations.append({"input": raw, "result": result, "method": method})
    return explanations


def parse_user_input(text: str, vocab: set[str]) -> list[str]:
    """Input user dipisah koma -> list bahan baku (normalisasi + sinonim + fuzzy match)."""
    return [item["result"] for item in explain_user_input(text, vocab) if item["result"]]
