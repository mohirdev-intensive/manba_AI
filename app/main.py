"""Web server. Run locally: uvicorn app.main:app --reload"""
import logging
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, StringConstraints

from app.answer import Model, Status, answer_question
from app.chunking import load_folder
from app.config import DOCUMENTS, INDEX, PROMPT, VERSION
from app.llm import Gemini, LLMError
from app.search import load_index

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="manba_AI", version=VERSION)
index = load_index(INDEX, load_folder(DOCUMENTS))
instructions = PROMPT.read_text(encoding="utf-8")


class AskRequest(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]


class Source(BaseModel):
    id: str
    document: str
    effective_date: str
    section: str
    clause: str
    text: str


class AskResponse(BaseModel):
    status: Status
    answer: str
    sources: list[Source]


@lru_cache
def get_model() -> Model:
    return Gemini.from_env()


def model_or_503() -> Model:
    try:
        return get_model()
    except LLMError as error:
        logger.error("%s", error)
        raise HTTPException(503, "Xizmat hozircha sozlanmagan.") from error


@app.get("/health")
def health() -> dict[str, str]:
    """Shows that the server is up and which version is deployed."""
    return {"status": "ok", "version": VERSION}


@app.post("/api/ask")
def ask(request: AskRequest, model: Annotated[Model, Depends(model_or_503)]) -> AskResponse:
    try:
        result = answer_question(request.question, index, model, instructions)
    except LLMError as error:
        logger.error("%s", error)
        raise HTTPException(503, "Javob olib bo'lmadi. Birozdan keyin qayta urinib ko'ring.") from error
    # The question itself is not logged: it may contain personal data.
    logger.info(
        "ask status=%s input_tokens=%d output_tokens=%d",
        result.status, result.usage.input_tokens, result.usage.output_tokens,
    )
    return AskResponse(
        status=result.status,
        answer=result.text,
        sources=[
            Source(
                id=p.id,
                document=p.document_title,
                effective_date=p.effective_date,
                section=p.section,
                clause=p.clause,
                text=p.text,
            )
            for p in result.sources
        ],
    )
