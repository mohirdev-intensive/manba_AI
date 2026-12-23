"""Find the passages that may answer a question.

Embeddings match the meaning, also between Uzbek and Russian. BM25 matches exact words
and numbers. Reciprocal rank fusion joins the two rankings without tuning their scales.
"""
import hashlib
import math
import re
from collections import Counter
from pathlib import Path
from typing import Literal

import numpy as np

from app.chunking import Passage
from app.llm import DIMENSIONS, EMBEDDING_MODEL

Mode = Literal["embedding", "keyword", "hybrid"]

APOSTROPHES = re.compile("[\u2018\u2019\u02bb\u02bc`\u00b4]")
STEM_LENGTH = 6  # Uzbek and Russian add endings: "kartani", "kartaning" -> "kartan"
RRF_K = 60  # the usual constant for reciprocal rank fusion


def tokens(text: str) -> list[str]:
    text = APOSTROPHES.sub("'", text.casefold())
    return [word[:STEM_LENGTH] for word in re.findall(r"\w+(?:'\w+)*", text)]


class BM25:
    def __init__(self, texts: list[str], k1: float = 1.5, b: float = 0.75):
        self._counts = [Counter(tokens(text)) for text in texts]
        lengths = [sum(counts.values()) for counts in self._counts]
        average = sum(lengths) / len(lengths)
        self._norms = [k1 * (1 - b + b * length / average) for length in lengths]
        self._k1 = k1
        document_counts = Counter(word for counts in self._counts for word in counts)
        total = len(texts)
        self._idf = {
            word: math.log(1 + (total - count + 0.5) / (count + 0.5))
            for word, count in document_counts.items()
        }

    def scores(self, query: str) -> np.ndarray:
        words = [word for word in set(tokens(query)) if word in self._idf]
        return np.array(
            [
                sum(
                    self._idf[word] * counts[word] * (self._k1 + 1) / (counts[word] + norm)
                    for word in words
                )
                for counts, norm in zip(self._counts, self._norms)
            ]
        )


class PassageIndex:
    def __init__(self, passages: list[Passage], vectors: np.ndarray):
        if len(passages) != len(vectors):
            raise ValueError("every passage needs exactly one vector")
        self.passages = passages
        self._vectors = vectors
        self._bm25 = BM25([passage.search_text for passage in passages])

    def search(
        self, question: str, vector: np.ndarray, limit: int = 5, mode: Mode = "embedding"
    ) -> list[Passage]:
        rankings = []
        if mode in ("embedding", "hybrid"):
            rankings.append(_ranking(self._vectors @ vector))
        if mode in ("keyword", "hybrid"):
            keyword_scores = self._bm25.scores(question)
            rankings.append([i for i in _ranking(keyword_scores) if keyword_scores[i] > 0])

        fused: Counter[int] = Counter()
        for ranking in rankings:
            for position, passage_index in enumerate(ranking, start=1):
                fused[passage_index] += 1 / (RRF_K + position)
        return [self.passages[i] for i, _ in fused.most_common(limit)]


def fingerprint(passages: list[Passage]) -> str:
    """Changes when a document or the embedding model changes, so the index is rebuilt."""
    content = "\n".join(f"{p.id}|{p.search_text}" for p in passages)
    return hashlib.sha256(f"{EMBEDDING_MODEL}|{DIMENSIONS}|{content}".encode()).hexdigest()


def save_vectors(path: Path, passages: list[Passage], vectors: np.ndarray) -> None:
    np.savez(path, vectors=vectors, fingerprint=fingerprint(passages))


def load_index(path: Path, passages: list[Passage]) -> PassageIndex:
    with np.load(path) as data:
        if str(data["fingerprint"]) != fingerprint(passages):
            raise ValueError("the index is out of date, run: python -m app.build_index")
        return PassageIndex(passages, data["vectors"])


def _ranking(scores: np.ndarray) -> list[int]:
    return [int(i) for i in np.argsort(-scores, kind="stable")]
