import re
from pathlib import Path

import pytest

from app.chunking import load_folder, split_document

DOCUMENTS = Path("documents/namuna-bank")

SAMPLE = """
NAMUNA BANK
TARIFLAR
Tahrir: 7 · Kuchga kirgan sana: 2026-11-15

1-bo'lim. Kreditlar
1.1. Ariza: bepul.
1.2. Muddatidan oldin to'lash:
qarzning 1%.

2-bo'lim. Kartalar
2.1. Karta ochish: 25 000 so'm.
"""


def test_each_clause_becomes_one_passage_with_its_source():
    passages = split_document("tariflar", SAMPLE)

    assert [p.id for p in passages] == ["tariflar#1.1", "tariflar#1.2", "tariflar#2.1"]
    assert passages[2].document_title == "TARIFLAR"
    assert passages[2].effective_date == "2026-11-15"
    assert passages[2].section == "Kartalar"


def test_a_clause_can_continue_on_the_next_line():
    assert split_document("t", SAMPLE)[1].text == "Muddatidan oldin to'lash: qarzning 1%."


def test_search_text_includes_the_headings():
    assert split_document("t", SAMPLE)[0].search_text == "TARIFLAR. Kreditlar. Ariza: bepul."


def test_russian_sections_are_recognised():
    text = "ЛИМИТЫ\nДата: 2026-01-01\nРаздел 1. Наличные\n1.1. Не более 100."
    assert split_document("t", text)[0].section == "Наличные"


@pytest.mark.parametrize(
    "text",
    [
        "TARIFLAR\nSana: 2026-01-01\nBandsiz matn",
        "TARIFLAR\nSana: 2026-01-01",
        "TARIFLAR\nSana: 2026-01-01\n1.1. Bir.\n1.1. Ikki.",
        "TARIFLAR\n1.1. Sanasi yo'q hujjat.",
    ],
)
def test_a_document_we_cannot_cite_is_rejected(text):
    with pytest.raises(ValueError):
        split_document("t", text)


def test_no_clause_of_the_sample_documents_is_lost():
    passages = load_folder(DOCUMENTS)
    raw = "\n".join(p.read_text(encoding="utf-8") for p in DOCUMENTS.glob("*.txt"))

    assert len(passages) == len(re.findall(r"^\d+\.\d+\. ", raw, flags=re.M))
    assert len({p.id for p in passages}) == len(passages)
    assert all(p.section for p in passages)
