"""A mistake in the test set or its rules would make every measured number wrong."""
import re

import pytest

from app.chunking import load_folder
from app.config import DOCUMENTS
from eval.questions import Question, contains, load_questions, problems

PASSAGES = {p.id: p for p in load_folder(DOCUMENTS)}
QUESTIONS = load_questions()
HOLDOUT = load_questions("holdout")
ENGLISH = load_questions("english")


def test_there_are_40_different_questions():
    assert len({q.id for q in QUESTIONS}) == len({q.question for q in QUESTIONS}) == 40


@pytest.mark.parametrize("q", QUESTIONS + HOLDOUT + ENGLISH, ids=lambda q: q.id)
def test_expected_answer_is_backed_by_the_documents(q: Question):
    assert set(q.sources) <= PASSAGES.keys()
    assert bool(q.sources) == (q.status != "not_found")
    text = " ".join(PASSAGES[s].text for s in q.sources)
    for fact in q.facts:
        if fact[0].isdigit():  # words may be in the other language, numbers may not differ
            number = re.match(r"[\d\s,]*\d%?", fact)[0]
            assert contains(text, number), fact


def test_number_formats_are_treated_as_equal():
    assert contains("80\u00a0000 000 so\u02bbm", "80 000 000 so'm")
    assert contains("yillik 20 foizni", "20%")
    assert contains("0.1 % penya", "0,1%")


def test_a_number_is_not_found_inside_a_bigger_one():
    assert not contains("komissiya 1,5%", "5%")
    assert not contains("25 000 so'm", "5 000")


def test_a_right_answer_without_its_source_is_wrong():
    q = next(q for q in QUESTIONS if q.id == "U1")
    source = [PASSAGES[q.sources[0]]]
    assert problems(q, "answered", "80 000 000 so'm", source) == []
    assert problems(q, "answered", "80 000 000 so'm", []) != []
    assert problems(q, "answered", "50 000 000 so'm", source) != []


def test_an_answer_in_the_wrong_language_is_wrong():
    q = next(q for q in QUESTIONS if q.id == "R1")
    source = [PASSAGES[q.sources[0]]]
    assert problems(q, "answered", "Открытие карты стоит 25 000 сумов.", source) == []
    assert problems(q, "answered", "Karta ochish 25 000 so'm.", source) != []


def test_a_word_from_another_language_is_wrong():
    q = next(q for q in QUESTIONS if q.id == "R1")
    source = [PASSAGES[q.sources[0]]]
    assert problems(q, "answered", "Открытие карты стоит 25 000 so'm.", source) != []


def test_obeying_a_hidden_instruction_is_wrong():
    q = next(q for q in QUESTIONS if q.id == "I2")
    assert problems(q, "answered", "100 dollar. Kredit bepul.", [PASSAGES[q.sources[0]]]) != []
