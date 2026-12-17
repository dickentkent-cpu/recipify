"""Pencarian resep berdasarkan NAMA masakan ("nasi goreng", "ayam geprek", "nasgor").

Metode:
1. Normalisasi judul & query: lowercase, buang emoji/angka, kamus slang (nasgor -> nasi goreng).
2. TF-IDF karakter n-gram (3-5 huruf, analyzer "char_wb") -> tahan typo,
   misalnya "nasi gorng" tetap mirip dengan "nasi goreng".
3. Skor = TITLE_CHAR_WEIGHT x Cosine(n-gram) + TITLE_WORD_WEIGHT x Word Coverage
   - Word Coverage = kata query yang ada di judul / jumlah kata query
     (sama persis atau typo dengan Levenshtein ratio >= FUZZY_THRESHOLD), agar
     "ayam kecap" lebih memilih judul yang memang berisi kedua kata itu.
4. Skor < TITLE_MIN_SCORE dibuang; hasil yang hampir seri diurutkan berdasarkan Loves.
"""

from __future__ import annotations

import re
import unicodedata

import pandas as pd
from rapidfuzz import fuzz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

from recipify import config
from recipify.lexicon import PANTRY_STAPLES, TITLE_SYNONYMS

_NON_ALPHA_RE = re.compile(r"[^a-z\s]")
_SPACES_RE = re.compile(r"\s+")
_SYNONYM_RE = re.compile(
    r"\b(?:" + "|".join(map(re.escape, sorted(TITLE_SYNONYMS, key=len, reverse=True))) + r")\b"
)


def normalize_title(text: str) -> str:
    """"Nasgor Kampung 🔥 (ala abang2)" -> "nasi goreng kampung ala abang"."""
    text = unicodedata.normalize("NFKD", str(text).lower()).encode("ascii", "ignore").decode()
    text = _NON_ALPHA_RE.sub(" ", text)
    text = _SPACES_RE.sub(" ", text).strip()
    text = _SYNONYM_RE.sub(lambda m: TITLE_SYNONYMS[m.group(0)], text)
    return _SPACES_RE.sub(" ", text).strip()


def _word_in(word: str, words: set[str]) -> bool:
    """Kata query ada di judul: sama persis, atau mirip (typo) dengan Levenshtein ratio."""
    if word in words:
        return True
    if len(word) < 4:  # kata pendek rawan salah cocok ("mie" vs "mi")
        return False
    return any(fuzz.ratio(word, other) >= config.FUZZY_THRESHOLD for other in words)


class TitleSearch:
    """Indeks judul resep untuk pencarian berdasarkan nama masakan."""

    def __init__(self, recipes: pd.DataFrame) -> None:
        self.recipes = recipes.reset_index(drop=True)
        self.titles: list[str] = [normalize_title(t) for t in self.recipes["Title"]]
        self.title_words: list[set[str]] = [set(t.split()) for t in self.titles]
        self.loves: list[int] = [int(v) for v in self.recipes["Loves"]]
        self.vectorizer = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, min_df=2
        )
        self.matrix = self.vectorizer.fit_transform(self.titles)

    def search(self, query: str, k: int = config.TOP_K) -> list[dict]:
        """Kembalikan Top-K resep yang judulnya paling mirip dengan query."""
        normalized = normalize_title(query)
        if not normalized:
            return []
        query_words = normalized.split()
        cosines = linear_kernel(self.vectorizer.transform([normalized]), self.matrix).ravel()

        # Hanya hitung coverage untuk kandidat yang cukup mirip agar cepat.
        candidate_count = min(len(cosines), max(k * 30, 300))
        candidates = cosines.argsort()[::-1][:candidate_count]
        scored = []
        for index in candidates:
            cosine = float(cosines[index])
            words = self.title_words[index]
            coverage = sum(1 for word in query_words if _word_in(word, words)) / len(query_words)
            score = config.TITLE_CHAR_WEIGHT * cosine + config.TITLE_WORD_WEIGHT * coverage
            if score >= config.TITLE_MIN_SCORE:
                scored.append((score, self.loves[index], int(index), cosine, coverage))

        # Skor dibulatkan 2 desimal: judul yang hampir sama diurutkan berdasarkan popularitas.
        scored.sort(key=lambda item: (round(item[0], 2), item[1]), reverse=True)
        return [self._to_result(*item) for item in scored[:k]]

    def _to_result(self, score: float, loves: int, index: int, cosine: float, coverage: float) -> dict:
        row = self.recipes.iloc[index]
        ingredients = [item for item in str(row["ingredients_clean"]).split("|") if item]
        return {
            "mode": "name",
            "id": int(row["id"]),
            "title": str(row["Title"]),
            "category": str(row["Category"]),
            "score": score,
            "cosine": cosine,
            "coverage": coverage,
            "main": [item for item in ingredients if item not in PANTRY_STAPLES],
            "owned": [],
            "missing": [],
            "loves": loves,
            "url": str(row["URL"]),
            "steps": [s for s in str(row["steps_list"]).split("|") if s.strip()],
            "ingredients_raw": [s.strip() for s in str(row["Ingredients"]).split("--") if s.strip()],
        }
