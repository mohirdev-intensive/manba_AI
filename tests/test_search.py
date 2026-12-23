import numpy as np
import pytest

from app.chunking import Passage, load_folder
from app.config import DOCUMENTS, INDEX
from app.search import PassageIndex, fingerprint, load_index, tokens


def passage(number: int, text: str) -> Passage:
    return Passage(f"d#{number}", "d", "Hujjat", "2026-01-01", "Bo'lim", str(number), text)


PASSAGES = [passage(1, "Karta bepul bloklanadi"), passage(2, "Omonat 12 oyga"), passage(3, "Kredit")]
INDEXED = PassageIndex(PASSAGES, np.eye(3, dtype=np.float32))


def test_embedding_search_ranks_by_similarity():
    found = INDEXED.search("?", np.array([0.1, 0.2, 0.9]), limit=2, mode="embedding")
    assert [p.id for p in found] == ["d#3", "d#2"]


def test_keyword_search_returns_only_passages_with_a_common_word():
    found = INDEXED.search("kartani bloklash", np.zeros(3), mode="keyword")
    assert [p.id for p in found] == ["d#1"]


def test_hybrid_search_prefers_a_passage_found_both_ways():
    found = INDEXED.search("omonat", np.array([0.9, 0.8, 0.0]), mode="hybrid")
    assert found[0].id == "d#2"


def test_different_apostrophes_are_the_same_letter():
    assert tokens("so\u02bbm") == tokens("so\u2018m") == tokens("SO'M")


def test_a_changed_document_changes_the_fingerprint():
    assert fingerprint(PASSAGES) != fingerprint(PASSAGES[:2] + [passage(3, "Kredit 2")])


def test_the_saved_index_matches_the_documents():
    load_index(INDEX, load_folder(DOCUMENTS))  # raises when the index must be rebuilt


def test_every_passage_needs_a_vector():
    with pytest.raises(ValueError):
        PassageIndex(PASSAGES, np.eye(2))
