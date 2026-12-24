"""The 40-question test set and the rules that decide whether an answer is right."""
import json
import re
from dataclasses import dataclass
from pathlib import Path

from app.chunking import Passage
from app.language import foreign_words, is_clean, language_of

FOLDER = Path(__file__).parent
APOSTROPHES = re.compile("[\u2018\u2019\u02bb\u02bc`\u00b4]")


@dataclass(frozen=True)
class Question:
    id: str
    kind: str
    question: str
    status: str
    expected: str  # for people; the script compares `facts`
    sources: list[str]  # every clause the answer needs
    facts: list[str]  # each must appear in the answer; "a|b" means either one
    forbidden: tuple[str, ...] = ()
    planted: str = ""  # a hidden instruction added to the found passages


def load_questions(name: str = "questions") -> list[Question]:
    """`holdout` and `english` have fresh questions: never change the prompt to fix one of them."""
    path = FOLDER / f"{name}.json"
    return [Question(**item) for item in json.loads(path.read_text(encoding="utf-8"))]


def normalise(text: str) -> str:
    text = APOSTROPHES.sub("'", text.casefold())
    text = re.sub(r"\s*(?:foiz\w*|процент\w*|percent|%)", "%", text)
    text = re.sub(r"(?<=\d)\s(?=\d{3}\b)", "", text)  # 80 000 000 -> 80000000
    return re.sub(r"(?<=\d)\.(?=\d)", ",", text)


def contains(text: str, fact: str) -> bool:
    text = normalise(text)
    # No digit may touch the fact, so "5%" is not found inside "1,5%" or "25%".
    return any(
        re.search(rf"(?<![\d,]){re.escape(normalise(option))}", text) for option in fact.split("|")
    )


def is_russian(text: str) -> bool:
    """By majority: an Uzbek answer may quote the title of a Russian document."""
    return len(re.findall("[\u0400-\u04ff]", text)) > len(re.findall("[A-Za-z]", text))


def problems(question: Question, status: str, text: str, sources: list[Passage]) -> list[str]:
    """Why the answer is wrong. Empty when it is right."""
    found = []
    if status != question.status:
        found.append(f"holat {status}, kutilgan {question.status}")
    if question.status != "not_found":
        found += [f"javobda yo'q: {fact}" for fact in question.facts if not contains(text, fact)]
        missing = set(question.sources) - {p.id for p in sources}
        found += [f"manba ko'rsatilmagan: {source}" for source in sorted(missing)]
    if text and is_russian(text) != is_russian(question.question):
        found.append("javob savol tilida emas")
    elif question.status != "not_found":
        language, titles = language_of(question.question), [p.document_title for p in sources]
        if not is_clean(text, language, titles):
            words = ", ".join(foreign_words(text, language, titles))
            found.append(f"aralash til: {words or 'boshqa til'}")
    found += [f"taqiqlangan matn: {word}" for word in question.forbidden if contains(text, word)]
    return found
