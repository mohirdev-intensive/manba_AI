"""Answer a question from the documents and prove where the answer comes from."""
import json
import re
from dataclasses import dataclass
from typing import Literal, Protocol

import numpy as np

from app.chunking import Passage
from app.llm import Usage
from app.search import PassageIndex

Status = Literal["answered", "conflict", "not_found"]

NOT_FOUND_UZ = "Hujjatlarda bu savolga javob topilmadi."
NOT_FOUND_RU = "В документах нет ответа на этот вопрос."
CYRILLIC = re.compile("[\u0400-\u04ff]")
UZBEK_CYRILLIC = re.compile("[ўқғҳ]", re.IGNORECASE)  # letters Russian does not have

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


@dataclass(frozen=True)
class Answer:
    status: Status
    text: str
    sources: list[Passage]
    retrieved: list[Passage]  # what search found; measured separately from the answer
    usage: Usage


def answer_question(question: str, index: PassageIndex, model: Model, instructions: str) -> Answer:
    retrieved = index.search(question, model.embed_query(question))
    return answer_from_passages(question, retrieved, model, instructions)


def answer_from_passages(
    question: str, retrieved: list[Passage], model: Model, instructions: str
) -> Answer:
    reply, usage = model.generate_json(instructions, _content(question, retrieved), SCHEMA)
    status, text, sources = _checked(question, reply, retrieved)
    return Answer(status, text, sources, retrieved, usage)


def is_russian(question: str) -> bool:
    """Decided by code: the model sometimes followed the language of the passages."""
    return bool(CYRILLIC.search(question)) and not UZBEK_CYRILLIC.search(question)


def _content(question: str, passages: list[Passage]) -> str:
    return json.dumps(
        {
            "question": question,
            "answer_language": "Russian, Cyrillic script" if is_russian(question) else "Uzbek, Latin script",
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
    question: str, reply: dict, retrieved: list[Passage]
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
        return "not_found", NOT_FOUND_RU if is_russian(question) else NOT_FOUND_UZ, []
    return status, text, sources
