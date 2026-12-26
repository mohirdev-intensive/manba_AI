"""Web server. Run locally: uvicorn app.main:app --reload"""
import asyncio
import hmac
import json
import logging
import re
import secrets
import threading
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from functools import lru_cache
from typing import Annotated, Literal
from urllib.parse import unquote

import numpy as np
from fastapi import Cookie, Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StringConstraints
from starlette.requests import ClientDisconnect

from app.answer import Answer, Model, Status, answer_from_passages, answer_question
from app.chunking import Passage, load_folder
from app.config import COLLECTION, DOCUMENTS, INDEX, PROMPT, SAMPLE_FILES, STATIC, VERSION, Settings
from app.database import DatabaseStore
from app.limits import DailyBudget, RateLimiter, client_key
from app.llm import Gemini, LLMError, embedding_cost
from app.search import load_index
from app.stats import DailyStats
from app.uploads import (
    FEW_PASSAGES, LIFETIME_SECONDS, MAX_FILE_BYTES, StorageError, Upload, UploadError, UploadStore,
    clean_title, read_file,
)

logger = logging.getLogger("uvicorn.error")

MAX_BODY_BYTES = 10_000
# Questions wait for the provider in worker threads that all pages share. The cap keeps the site
# alive when the provider is slow, and keeps the daily budget from being overshot by many at once.
MAX_QUESTIONS_AT_ONCE = 5
MAX_UPLOADS_AT_ONCE = 1  # reading a file takes memory, and the free server has 512 MB
RECEIVE_SECONDS = 30  # to send one file
UPLOADS_PER_DAY = 30  # per visitor: one person must not fill the memory shared by all
CLEAN_EVERY_SECONDS = 60 * 60
OWNER_COOKIE = "manba_owner"
SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; "
    "base-uri 'none'; form-action 'self'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-cache",  # after a deploy, visitors get the new page at once
}


async def forget_old_uploads() -> None:
    """At the start and then every hour. Not in /health: the host asks for that every few seconds,
    and a free database that never sleeps runs out of its monthly hours."""
    while True:
        try:
            await asyncio.to_thread(uploads.forget_old)
        except StorageError:
            pass  # already logged; expired documents stay hidden, the next hour tries again
        await asyncio.sleep(CLEAN_EVERY_SECONDS)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    if settings.secure_cookies and not settings.database_url:
        logger.warning("DATABASE_URL is empty: uploaded documents are lost when the server restarts")
    cleaning = asyncio.create_task(forget_old_uploads())
    yield
    cleaning.cancel()


app = FastAPI(
    title="manba_AI", version=VERSION, docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan
)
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
uploads = DatabaseStore(settings.database_url) if settings.database_url else UploadStore()
sample_files = json.loads((SAMPLE_FILES / "files.json").read_text(encoding="utf-8"))
reads_per_client = RateLimiter(60)
uploads_per_client = RateLimiter(UPLOADS_PER_DAY, window=24 * 60 * 60)
reading = threading.BoundedSemaphore(MAX_UPLOADS_AT_ONCE)


class AskRequest(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]
    collection: Literal["sample", "mine"] = "sample"


class Source(BaseModel):
    id: str
    document_id: str
    document: str
    effective_date: str
    section: str
    clause: str
    text: str
    place: str


class AskResponse(BaseModel):
    status: Status
    answer: str
    sources: list[Source]


@app.middleware("http")
async def protect(request: Request, call_next):
    if request.method == "POST":
        limit = MAX_FILE_BYTES if request.url.path == "/api/uploads" else MAX_BODY_BYTES
        length = request.headers.get("content-length", "")
        chunked = "transfer-encoding" in request.headers  # would make Content-Length a lie
        if chunked or not length.isdigit() or int(length) > limit:
            return JSONResponse({"detail": "So'rov juda katta."}, 413)
    response = await call_next(request)
    response.headers.update(SECURITY_HEADERS)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"  # answers may hold private text
    return response


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
    """Never repeats the input: it may be private, or impossible to encode."""
    return JSONResponse({"detail": "Savol 3 tadan 500 tagacha belgidan iborat bo'lsin."}, 422)


@app.exception_handler(StorageError)
async def storage_failed(request: Request, error: StorageError) -> JSONResponse:
    return JSONResponse({"detail": "Yuklangan hujjatlar bazasi hozir javob bermayapti. Birozdan keyin urinib ko'ring."}, 503)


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


def may_read(request: Request) -> None:
    """Pages that need no code still reach the database, which has a monthly limit."""
    if not reads_per_client.allow(client_ip(request)):
        raise HTTPException(429, "Savollar juda tez-tez yuborildi. Bir daqiqadan keyin urinib ko'ring.")


Owner = Annotated[str, Cookie(alias=OWNER_COOKIE)]
UPLOAD_ID = re.compile(r"u-[0-9a-f]{16}")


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
        "uploads": settings.uploads,
        "sample_files": sample_files,
        "documents": [{"id": id, "title": title} for id, title in titles.items()],
    }


@app.get("/api/documents/{document_id}", dependencies=[Depends(may_read)])
def get_document(document_id: str, owner: Owner = "") -> dict:
    found = [p for p in passages if p.document_id == document_id]
    if UPLOAD_ID.fullmatch(document_id):
        found = [p for u in uploads.list(owner) if u.id == document_id for p in u.passages]
    if not found:
        raise HTTPException(404, "Bunday hujjat yo'q.")
    return {
        "title": found[0].document_title,
        "effective_date": found[0].effective_date,
        "clauses": [
            {"clause": p.clause, "section": p.place or p.section, "text": p.text} for p in found
        ],
    }


@app.get("/api/stats")
def get_stats() -> dict:
    """Counts only, for everyone on the site together."""
    return stats.summary()


@app.post("/api/access", dependencies=[Depends(allowed)])
def check_access() -> dict[str, bool]:
    return {"ok": True}


@app.post("/api/ask", dependencies=[Depends(allowed)])
def ask(
    request: AskRequest, model: Annotated[Model, Depends(model_or_503)], owner: Owner = ""
) -> AskResponse:
    mine = uploads.list(owner) if request.collection == "mine" else []
    if request.collection == "mine" and not mine:
        raise HTTPException(409, "Avval hujjat yuklang. Eski hujjatlaringiz 24 soatdan keyin o'chgan bo'lishi mumkin.")
    if not budget.available():
        raise HTTPException(503, "Bugungi savollar limiti tugadi. Ertaga qayta urinib ko'ring.")
    if not everyone.allow("all"):
        raise HTTPException(429, "Hozir savollar ko'p. Bir daqiqadan keyin urinib ko'ring.")
    if not asking.acquire(blocking=False):
        raise HTTPException(503, "Hozir savollar ko'p. Bir necha soniyadan keyin urinib ko'ring.")
    try:
        if mine:
            result = answer_from_uploads(request.question, owner, mine, model)
        else:
            result = answer_question(request.question, index, model, instructions)
    except LLMError as error:
        budget.spend(error.cost)
        logger.error("%s", error)
        raise HTTPException(503, "Javob olib bo'lmadi. Birozdan keyin qayta urinib ko'ring.") from error
    finally:
        asking.release()
    budget.spend(result.usage.cost)
    # Everyone sees the statistics, so nothing from a private document may get into them.
    stats.record(result.status, result.sources if request.collection == "sample" else [])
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
                place=p.place,
            )
            for p in result.sources
        ],
    )


def answer_from_uploads(question: str, owner: str, mine: list[Upload], model: Model) -> Answer:
    everything = [p for upload in mine for p in upload.passages]
    if len(everything) <= FEW_PASSAGES:
        return answer_from_passages(question, everything, model, instructions)
    for upload in mine:
        if not upload.embedded:
            uploads.save_vectors(owner, upload, embed(upload.title, upload.passages, model))
    return answer_question(question, uploads.index(owner, mine), model, instructions)


def embed(title: str, found: list[Passage], model: Model) -> np.ndarray:
    texts = [f"{p.section}. {p.text}" for p in found]
    budget.spend(embedding_cost(texts))
    return model.embed_documents([(title, text) for text in texts])


def describe(upload: Upload) -> dict[str, str]:
    return {"id": upload.id, "title": upload.title, "size": upload.size}


def uploads_open(x_consent: Annotated[str, Header()] = "") -> None:
    if settings.uploads == "off":
        raise HTTPException(403, "Hujjat yuklash bu saytda hali yoqilmagan.")
    if settings.uploads == "samples":
        raise HTTPException(403, "Bu saytda hozircha faqat namuna fayllarni yuklash mumkin.")
    if x_consent != "yes":
        raise HTTPException(400, "Avval matn yuborilishiga rozilik bering.")


def place_to_read(request: Request) -> Iterator[None]:
    """Taken before the file comes in, so waiting files cannot fill the memory."""
    if not reading.acquire(blocking=False):
        raise HTTPException(503, "Hozir boshqa hujjat o'qilmoqda. Bir necha soniyadan keyin urinib ko'ring.")
    try:
        if not uploads_per_client.allow(client_ip(request)):
            raise HTTPException(429, "Bugun juda ko'p hujjat yukladingiz. Ertaga urinib ko'ring.")
        yield
    finally:
        reading.release()


async def received_file(request: Request) -> bytes:
    try:
        async with asyncio.timeout(RECEIVE_SECONDS):
            return await request.body()
    except (TimeoutError, ClientDisconnect) as error:
        raise HTTPException(408, "Fayl to'liq kelmadi. Internetni tekshirib, qayta urinib ko'ring.") from error


def remember_owner(response: Response, owner: str) -> str:
    """The visitor cannot choose an easy secret: a short one is replaced."""
    owner = owner if len(owner) >= 40 else secrets.token_urlsafe(32)
    response.set_cookie(
        OWNER_COOKIE, owner, max_age=LIFETIME_SECONDS, httponly=True, samesite="strict",
        secure=settings.secure_cookies,
    )
    return owner


@app.get("/api/uploads", dependencies=[Depends(may_read)])
def list_uploads(response: Response, owner: Owner = "") -> list[dict[str, str]]:
    """The page asks this first, so the cookie exists before any upload starts."""
    remember_owner(response, owner)
    return [describe(upload) for upload in uploads.list(owner)]


# The file is the whole request body, so no form parser is needed. The checks in the decorator
# run before the body is read.
@app.post("/api/uploads", dependencies=[Depends(allowed), Depends(uploads_open), Depends(place_to_read)])
def add_upload(
    response: Response,
    data: Annotated[bytes, Depends(received_file)],
    model: Annotated[Model, Depends(model_or_503)],
    x_file_name: Annotated[str, Header()] = "",
    owner: Owner = "",
) -> dict[str, str]:
    return describe(read_and_keep(remember_owner(response, owner), unquote(x_file_name), data, model))


# The visitor sends only a name from our list, never text, so this is safe on the free tier.
# The file is really read, but the provider is not called, so its refusal cannot stop the upload.
@app.post("/api/uploads/samples/{name}", dependencies=[Depends(allowed), Depends(place_to_read)])
def add_sample(name: str, response: Response, owner: Owner = "") -> dict[str, str]:
    if settings.uploads == "off":
        raise HTTPException(403, "Hujjat yuklash bu saytda hali yoqilmagan.")
    if name not in [file["name"] for file in sample_files]:
        raise HTTPException(404, "Bunday namuna fayl yo'q.")
    owner = remember_owner(response, owner)
    for upload in uploads.list(owner):
        if upload.title == name:
            return describe(upload)
    try:
        uploads.check_room(owner)
        found, size = read_file(name, (SAMPLE_FILES / name).read_bytes())
        return describe(uploads.add(owner, name, size, found, None))
    except UploadError as error:
        raise HTTPException(422, str(error)) from error


def read_and_keep(owner: str, file_name: str, data: bytes, model: Model) -> Upload:
    if not budget.available():
        raise HTTPException(503, "Bugungi limit tugadi. Ertaga qayta urinib ko'ring.")
    try:
        title = clean_title(file_name)
        uploads.check_room(owner)
        found, size = read_file(title, data)
        # A short file may never need a search, so it uploads even when the provider refuses us.
        vectors = embed(title, found, model) if len(found) > FEW_PASSAGES else None
        upload = uploads.add(owner, title, size, found, vectors)
    except UploadError as error:
        raise HTTPException(422, str(error)) from error
    except LLMError as error:
        logger.error("%s", error)
        raise HTTPException(503, "Hujjat matni qabul qilinmadi. Bir daqiqadan keyin qayta urinib ko'ring.") from error
    logger.info("upload passages=%d", len(found))  # not the name: it may be private
    return upload


@app.delete("/api/uploads/{document_id}")
def delete_upload(document_id: str, owner: Owner = "") -> dict[str, bool]:
    if not uploads.delete(owner, document_id):
        raise HTTPException(404, "Bunday hujjat yo'q.")
    return {"ok": True}


app.mount("/static", StaticFiles(directory=STATIC), name="static")
