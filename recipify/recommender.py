"""Content-based recommendation: TF-IDF + Cosine Similarity + Coverage.

Final Score = ALPHA x Coverage + BETA x Cosine   (default 0.6 dan 0.4)
- Coverage : bahan utama resep yang dimiliki user / total bahan utama resep
- Cosine   : kemiripan vektor TF-IDF bahan user vs bahan resep
- Pantry staples (garam, gula, air, minyak, merica, penyedap) tidak dihitung.
- Resep dengan < MIN_MAIN_INGREDIENTS bahan utama tidak direkomendasikan.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from recipify import config
from recipify.lexicon import PANTRY_STAPLES


def split_ingredients(doc: str) -> list[str]:
    """Analyzer TF-IDF: satu bahan (dipisah "|") = satu token, bukan per kata."""
    return [item for item in doc.split("|") if item]


def ingredient_matches(user_item: str, recipe_item: str) -> bool:
    """Bahan dianggap cocok jika sama persis atau salah satu adalah versi umum dari yang lain.

    "cabai" cocok dengan "cabai rawit"; "tahu" cocok dengan "tahu sutra".
    """
    return (
        user_item == recipe_item
        or recipe_item.startswith(user_item + " ")
        or user_item.startswith(recipe_item + " ")
    )


def build_vectorizer() -> TfidfVectorizer:
    """TF-IDF dengan pengaturan default scikit-learn (smooth idf, normalisasi L2)."""
    return TfidfVectorizer(analyzer=split_ingredients)


class Recommender:
    """Rekomendasi resep berdasarkan bahan yang dimiliki user."""

    def __init__(
        self,
        recipes: pd.DataFrame,
        vectorizer: TfidfVectorizer | None = None,
        matrix=None,
    ) -> None:
        self.recipes = recipes.reset_index(drop=True)
        self.ingredients: list[list[str]] = [
            split_ingredients(str(doc)) for doc in self.recipes["ingredients_clean"]
        ]
        self.main_ingredients: list[list[str]] = [
            [item for item in items if item not in PANTRY_STAPLES] for items in self.ingredients
        ]
        self.loves: list[int] = [int(v) for v in self.recipes["Loves"]]
        documents = ["|".join(items) for items in self.main_ingredients]

        if vectorizer is None or matrix is None:
            vectorizer = build_vectorizer()
            matrix = vectorizer.fit_transform(documents)
        self.vectorizer = vectorizer
        self.matrix = matrix

        self.term_index: dict[str, int] = vectorizer.vocabulary_
        self.idf = vectorizer.idf_
        doc_freq = Counter(item for items in self.ingredients for item in set(items))
        self.doc_freq: dict[str, int] = dict(doc_freq)
        # Target fuzzy matching: bahan yang muncul di >= FUZZY_MIN_DF resep (+ pantry).
        self.vocab: set[str] = {
            item for item, count in doc_freq.items() if count >= config.FUZZY_MIN_DF
        } | PANTRY_STAPLES

    def ingredient_weight(self, ingredient: str) -> float:
        """Bobot IDF bahan (semakin jarang muncul = semakin khas = semakin penting)."""
        index = self.term_index.get(ingredient)
        return float(self.idf[index]) if index is not None else 0.0

    def recommend(self, user_ingredients: list[str], k: int = config.TOP_K) -> list[dict]:
        """Kembalikan Top-K resep, diurutkan berdasarkan Final Score lalu Loves."""
        user_items = list(dict.fromkeys(item for item in user_ingredients if item))
        user_main = [item for item in user_items if item not in PANTRY_STAPLES]
        if not user_main:
            return []

        query = self.vectorizer.transform(["|".join(user_main)])
        cosines = cosine_similarity(query, self.matrix).ravel()

        candidates = []
        for index, main in enumerate(self.main_ingredients):
            # Resep terlalu sederhana (mis. "telur rebus") selalu punya coverage tinggi -> dilewati.
            if len(main) < config.MIN_MAIN_INGREDIENTS:
                continue
            owned = [item for item in main if any(ingredient_matches(u, item) for u in user_main)]
            if not owned:
                continue
            coverage = len(owned) / len(main)
            cosine = float(cosines[index])
            score = config.ALPHA * coverage + config.BETA * cosine
            candidates.append((score, self.loves[index], index, coverage, cosine, owned))

        candidates.sort(key=lambda c: (c[0], c[1]), reverse=True)
        return [self._to_result(*candidate) for candidate in candidates[:k]]

    def _to_result(
        self, score: float, loves: int, index: int, coverage: float, cosine: float, owned: list[str]
    ) -> dict:
        row = self.recipes.iloc[index]
        main = self.main_ingredients[index]
        missing = sorted(
            (item for item in main if item not in owned),
            key=self.ingredient_weight,
            reverse=True,
        )
        return {
            "id": int(row["id"]),
            "title": str(row["Title"]),
            "category": str(row["Category"]),
            "score": score,
            "coverage": coverage,
            "cosine": cosine,
            "owned": owned,
            "missing": missing,
            "n_main": len(main),
            "loves": loves,
            "url": str(row["URL"]),
            "steps": [s for s in str(row["steps_list"]).split("|") if s.strip()],
            "ingredients_raw": [
                s.strip() for s in str(row["Ingredients"]).split("--") if s.strip()
            ],
        }


def save_index(recommender: Recommender, path: Path = config.INDEX_PATH) -> None:
    """Simpan vectorizer & matriks TF-IDF ke file joblib."""
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "vectorizer": recommender.vectorizer,
            "matrix": recommender.matrix,
            "n_recipes": len(recommender.recipes),
        },
        path,
    )


def load_recommender(recipes: pd.DataFrame, path: Path = config.INDEX_PATH) -> Recommender:
    """Pakai index tersimpan jika masih cocok dengan data; jika tidak, fit ulang (beberapa detik)."""
    data_path = config.PROCESSED_DATA_PATH
    if path.exists() and (not data_path.exists() or path.stat().st_mtime >= data_path.stat().st_mtime):
        try:
            index = joblib.load(path)
            if index.get("n_recipes") == len(recipes):
                return Recommender(recipes, index["vectorizer"], index["matrix"])
        except Exception:  # index rusak / versi library berbeda -> fit ulang
            pass
    return Recommender(recipes)
