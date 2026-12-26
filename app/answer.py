"""Answer a question from the documents and prove where the answer comes from."""
import json
from dataclasses import dataclass
from typing import Literal, Protocol

import numpy as np

from app.chunking import Passage
from app.language import NAMES, Language, is_clean, language_of
from app.llm import LLMError, Usage

Status = Literal["answered", "conflict", "not_found"]

NOT_FOUND: dict[Language, str] = {
    "uz": "Hujjatlarda bu savolga javob topilmadi.",
    "ru": "В документах нет ответа на этот вопрос.",
    "en": "The documents do not answer this question.",
}

SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "status": {"type": "STRING", "enum": ["answered", "conflict", "not_found"]},
        "answer": {"type": "STRING"},
        "sources": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
    "required": ["status", "answer", "sources"],
}


class Model(Protocol):
    def embed_query(self, question: str) -> np.ndarray: ...

    def embed_documents(self, items: list[tuple[str, str]]) -> np.ndarray: ...

    def generate_json(self, instructions: str, content: str, schema: dict) -> tuple[dict, Usage]: ...


class Index(Protocol):
    """PassageIndex in memory or DatabaseIndex in PostgreSQL."""

    def search(self, question: str, vector: np.ndarray) -> list[Passage]: ...


@dataclass(frozen=True)
class Answer:
    status: Status
    text: str
    sources: list[Passage]
    retrieved: list[Passage]  # what search found; measured separately from the answer
    usage: Usage


def answer_question(question: str, index: Index, model: Model, instructions: str) -> Answer:
    retrieved = index.search(question, model.embed_query(question))
    return answer_from_passages(question, retrieved, model, instructions)


def answer_from_passages(
    question: str, retrieved: list[Passage], model: Model, instructions: str
) -> Answer:
    language = language_of(question)
    titles = [p.document_title for p in retrieved]
    reply, usage = model.generate_json(instructions, _content(question, retrieved, NAMES[language]), SCHEMA)
    status, text, sources = _checked(language, reply, retrieved)

    if status != "not_found" and not is_clean(text, language, titles):
        # One more try. The first answer is right, only its language is mixed, so it stays
        # unless the second one says the same thing in clean words.
        strict = f"{NAMES[language]}. Every word must be in this language and script, except document names"
        try:
            reply, more = model.generate_json(instructions, _content(question, retrieved, strict), SCHEMA)
        except LLMError as error:
            more = Usage(0, 0, error.cost)
        else:
            again = _checked(language, reply, retrieved)
            if again[0] == status and is_clean(again[1], language, titles):
                status, text, sources = again
        usage += more
    return Answer(status, text, sources, retrieved, usage)


def _content(question: str, passages: list[Passage], answer_language: str) -> str:
    return json.dumps(
        {
            "question": question,
            "answer_language": answer_language,
            "passages": [
                {
                    "id": p.id,
                    "document": p.document_title,
                    "effective_date": p.effective_date,
                    "section": p.section,
                    "text": p.text,
                }
                for p in passages
            ],
        },
        ensure_ascii=False,
    )


def _checked(
    language: Language, reply: dict, retrieved: list[Passage]
) -> tuple[Status, str, list[Passage]]:
    """Trust nothing the model cites until it matches a passage we really found."""
    cited = reply.get("sources")
    cited = cited if isinstance(cited, list) else []
    sources = [passage for passage in retrieved if passage.id in cited]
    text = str(reply.get("answer") or "").strip()
    status = str(reply.get("status"))

    # A conflict is shown only when both sides can be shown.
    enough = {"answered": 1, "conflict": 2}.get(status)
    if enough is None or len(sources) < enough or not text:
        return "not_found", NOT_FOUND[language], []
    return status, text, sources
