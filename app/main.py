"""Web server. Run locally: uvicorn app.main:app --reload"""
import hmac
import json
import logging
import threading
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StringConstraints

from app.answer import Model, Status, answer_question
from app.chunking import load_folder
from app.config import COLLECTION, DOCUMENTS, INDEX, PROMPT, STATIC, VERSION, Settings
from app.limits import DailyBudget, RateLimiter, client_key
from app.llm import Gemini, LLMError
from app.search import load_index
from app.stats import DailyStats

logger = logging.getLogger("uvicorn.error")

MAX_BODY_BYTES = 10_000
# Questions wait for the provider in worker threads that all pages share. The cap keeps the site
# alive when the provider is slow, and keeps the daily budget from being overshot by many at once.
MAX_QUESTIONS_AT_ONCE = 5
SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; "
    "base-uri 'none'; form-action 'self'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-cache",  # after a deploy, visitors get the new page at once
}

app = FastAPI(title="manba_AI", version=VERSION, docs_url=None, redoc_url=None, openapi_url=None)
settings = Settings.from_env()
passages = load_folder(DOCUMENTS)
index = load_index(INDEX, passages)
instructions = PROMPT.read_text(encoding="utf-8")
collection = json.loads(COLLECTION.read_text(encoding="utf-8"))
per_client = RateLimiter(10)
everyone = RateLimiter(60)  # stays under the provider's limit of 100 embeddings per minute
budget = DailyBudget(settings.daily_budget_usd)
stats = DailyStats()
asking = threading.BoundedSemaphore(MAX_QUESTIONS_AT_ONCE)


class AskRequest(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]


class Source(BaseModel):
    id: str
    document_id: str
    document: str
    effective_date: str
    section: str
    clause: str
    text: str


class AskResponse(BaseModel):
    status: Status
    answer: str
    sources: list[Source]


@app.middleware("http")
async def protect(request: Request, call_next):
    if request.method == "POST":
        length = request.headers.get("content-length", "")
        chunked = "transfer-encoding" in request.headers  # would make Content-Length a lie
        if chunked or not length.isdigit() or int(length) > MAX_BODY_BYTES:
            return JSONResponse({"detail": "So'rov juda katta."}, 413)
    response = await call_next(request)
    response.headers.update(SECURITY_HEADERS)
    return response


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
    """Never repeats the input: it may be private, or impossible to encode."""
    return JSONResponse({"detail": "Savol 3 tadan 500 tagacha belgidan iborat bo'lsin."}, 422)


@lru_cache
def get_model() -> Model:
    return Gemini.from_env()


def model_or_503() -> Model:
    try:
        return get_model()
    except LLMError as error:
        logger.error("%s", error)
        raise HTTPException(503, "Xizmat hozircha sozlanmagan.") from error


def client_ip(request: Request) -> str:
    if settings.client_ip_header:
        return client_key(request.headers.get(settings.client_ip_header, ""))
    return client_key(request.client.host if request.client else "")


def allowed(request: Request, x_access_code: Annotated[str, Header()] = "") -> None:
    """The rate limit comes first, so the access code cannot be guessed quickly."""
    if not per_client.allow(client_ip(request)):
        raise HTTPException(429, "Savollar juda tez-tez yuborildi. Bir daqiqadan keyin urinib ko'ring.")
    if settings.access_code and not hmac.compare_digest(
        x_access_code.encode(), settings.access_code.encode()
    ):
        raise HTTPException(401, "Kirish kodi noto'g'ri.")


@app.get("/")
def page() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/health")
async def health() -> dict[str, str]:
    """Shows that the server is up and which version is deployed."""
    return {"status": "ok", "version": VERSION}


@app.get("/api/collection")
def get_collection() -> dict:
    """What the page needs before the first question."""
    titles = {p.document_id: p.document_title for p in passages}
    return {
        **collection,
        "code_required": bool(settings.access_code),
        "documents": [{"id": id, "title": title} for id, title in titles.items()],
    }


@app.get("/api/documents/{document_id}")
def get_document(document_id: str) -> dict:
    found = [p for p in passages if p.document_id == document_id]
    if not found:
        raise HTTPException(404, "Bunday hujjat yo'q.")
    return {
        "title": found[0].document_title,
        "effective_date": found[0].effective_date,
        "clauses": [{"clause": p.clause, "section": p.section, "text": p.text} for p in found],
    }


@app.get("/api/stats")
def get_stats() -> dict:
    """Counts only, for everyone on the site together."""
    return stats.summary()


@app.post("/api/access", dependencies=[Depends(allowed)])
def check_access() -> dict[str, bool]:
    return {"ok": True}


@app.post("/api/ask", dependencies=[Depends(allowed)])
def ask(request: AskRequest, model: Annotated[Model, Depends(model_or_503)]) -> AskResponse:
    if not budget.available():
        raise HTTPException(503, "Bugungi savollar limiti tugadi. Ertaga qayta urinib ko'ring.")
    if not everyone.allow("all"):
        raise HTTPException(429, "Hozir savollar ko'p. Bir daqiqadan keyin urinib ko'ring.")
    if not asking.acquire(blocking=False):
        raise HTTPException(503, "Hozir savollar ko'p. Bir necha soniyadan keyin urinib ko'ring.")
    try:
        result = answer_question(request.question, index, model, instructions)
    except LLMError as error:
        budget.spend(error.cost)
        logger.error("%s", error)
        raise HTTPException(503, "Javob olib bo'lmadi. Birozdan keyin qayta urinib ko'ring.") from error
    finally:
        asking.release()
    budget.spend(result.usage.cost)
    stats.record(result.status, result.sources)
    # The question itself is not logged: it may contain personal data.
    logger.info(
        "ask status=%s input_tokens=%d output_tokens=%d cost_usd=%.5f prompt=%s",
        result.status, result.usage.input_tokens, result.usage.output_tokens,
        result.usage.cost, PROMPT.stem,
    )
    return AskResponse(
        status=result.status,
        answer=result.text,
        sources=[
            Source(
                id=p.id,
                document_id=p.document_id,
                document=p.document_title,
                effective_date=p.effective_date,
                section=p.section,
                clause=p.clause,
                text=p.text,
            )
            for p in result.sources
        ],
    )


app.mount("/static", StaticFiles(directory=STATIC), name="static")
