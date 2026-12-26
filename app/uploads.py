"""Visitors' own documents: read, split, keep for a day, show only to their owner.

UploadStore keeps them in memory; app/database.py has the same methods over PostgreSQL.
"""
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from threading import Lock

import numpy as np

from app.chunking import Passage
from app.search import PassageIndex

MAX_FILE_BYTES = 10_000_000
MAX_FILES = 5
PASSAGE_LENGTH = 900
# One batch for the provider: its free tier takes 100 texts a minute. About 30 pages.
MAX_PASSAGES = 90
# So few passages all fit in one question: nothing to search, so no embeddings are needed.
FEW_PASSAGES = 15
MAX_TOTAL_PASSAGES = 5_000  # of all visitors together, about 20 MB of vectors
LIFETIME_SECONDS = 24 * 60 * 60
READ_TIMEOUT_SECONDS = 15

HEADING_NUMBER = re.compile(r"\d+\.\s")  # "2. To'lov tartibi"
CLAUSE_NUMBER = re.compile(r"\d+(?:\.\d+)+\.?\s")  # "2.1. Ijara haqi ..."

MESSAGES = {
    "type": "Faqat PDF, Word (.docx) yoki matn (.txt) fayl yuklash mumkin.",
    "size": "Fayl bo'sh yoki 10 MB dan katta.",
    "count": f"Ko'pi bilan {MAX_FILES} ta hujjat yuklash mumkin. Avval bittasini o'chiring.",
    "no_text": "Matn topilmadi. Fayl skaner qilingan rasm bo'lishi mumkin.",
    "encrypted": "Fayl parol bilan himoyalangan.",
    "too_long": "Hujjat juda uzun. Hozircha taxminan 30 betgacha bo'lgan fayl qabul qilinadi.",
    "broken": "Faylni o'qib bo'lmadi. U buzilgan bo'lishi mumkin.",
    "full": "Serverda hozir joy yo'q. Keyinroq urinib ko'ring.",
}


class UploadError(Exception):
    def __init__(self, code: str):
        super().__init__(MESSAGES[code])
        self.code = code


class StorageError(Exception):
    """The database did not answer. The reason is already in the log, without private data."""


@dataclass
class Upload:
    id: str
    title: str
    size: str  # "8 sahifa"
    passages: list[Passage]
    expires: float
    embedded: bool  # False: a sample or short file, embedded only when a search needs it
    vectors: np.ndarray | None = None  # only in memory; the database searches its own


def clean_title(name: str) -> str:
    name = re.split(r"[\\/]", name)[-1]
    name = re.sub(r"[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069\ud800-\udfff]", "", name).strip()
    return name[-120:] or "Hujjat"


def file_kind(title: str, data: bytes) -> str:
    """The name and the first bytes must agree."""
    if not 0 < len(data) <= MAX_FILE_BYTES:
        raise UploadError("size")
    kind = title.rsplit(".", 1)[-1].lower()
    real = {"pdf": b"%PDF-" in data[:1024], "docx": data[:4] == b"PK\x03\x04", "txt": b"\x00" not in data or data[:2] in (b"\xff\xfe", b"\xfe\xff")}
    if not real.get(kind):
        raise UploadError("type")
    return kind


def read_file(title: str, data: bytes) -> tuple[list[Passage], str]:
    kind = file_kind(title, data)
    # The reader is not handed our keys, only what Python needs to start on Windows. It is still
    # the same user on the same computer: this limits accidents, it is not a full sandbox.
    environment = {k: v for k, v in os.environ.items() if k.upper() == "SYSTEMROOT"}
    try:
        done = subprocess.run(
            [sys.executable, "-I", str(Path(__file__).with_name("extract.py")), kind],
            input=data, capture_output=True, timeout=READ_TIMEOUT_SECONDS, env=environment,
        )
        result = json.loads(done.stdout)
    except (subprocess.TimeoutExpired, ValueError) as error:
        raise UploadError("broken") from error
    if "error" in result:
        raise UploadError(result["error"])
    # One numbered clause per passage marks the exact text; a long document gets bigger passages.
    passages = split_blocks(title, result["blocks"], by_clause=True)
    if len(passages) > MAX_PASSAGES:
        passages = split_blocks(title, result["blocks"])
    if len(passages) > MAX_PASSAGES:
        raise UploadError("too_long")
    return passages, result["size"]


def split_blocks(title: str, blocks: list[dict], by_clause: bool = False) -> list[Passage]:
    """Joins short lines and cuts long ones, but never mixes two pages or two sections."""
    parts: list[dict] = []
    for block in blocks:
        for text in _pieces(block["text"]):
            last = parts[-1] if parts else None
            fits = last and last["group"] == block["group"] and len(last["text"]) + len(text) < PASSAGE_LENGTH
            if fits and not (by_clause and _starts_clause(text, last["text"])):
                last["text"] += "\n" + text
                last["end"] = block["number"]
            else:
                parts.append({**block, "text": text, "end": block["number"]})
    document_id = f"u-{secrets.token_hex(8)}"
    return [
        Passage(
            id=f"{document_id}#{number}",
            document_id=document_id,
            document_title=title,
            effective_date="",
            section=part["section"],
            clause=str(number),
            text=part["text"],
            place=_place(part),
        )
        for number, part in enumerate(parts, start=1)
    ]


def _place(part: dict) -> str:
    """ "4-sahifa" stays as it is; lines and paragraphs get their numbers: "3–5-qator"."""
    if not part["number"]:
        return part["place"]
    end = f"–{part['end']}" if part["end"] != part["number"] else ""
    return f"{part['number']}{end}-{part['place']}"


def _starts_clause(line: str, before: str) -> bool:
    """A heading stays together with its first clause, so the clause keeps its topic."""
    if CLAUSE_NUMBER.match(line):
        return any(CLAUSE_NUMBER.match(earlier) for earlier in before.split("\n"))
    return bool(HEADING_NUMBER.match(line))


def _pieces(text: str) -> list[str]:
    pieces = []
    while len(text) > PASSAGE_LENGTH:
        cut = text.rfind(". ", PASSAGE_LENGTH // 2, PASSAGE_LENGTH) + 1  # after a sentence
        cut = cut or text.rfind(" ", 1, PASSAGE_LENGTH)  # or at least after a word
        cut = cut if cut > 0 else PASSAGE_LENGTH
        pieces.append(text[:cut].strip())
        text = text[cut:].strip()
    return [*pieces, text] if text else pieces


class UploadStore:
    """Owners are known only by a random secret in their cookie; we keep just its hash."""

    def __init__(self, clock: Callable[[], float] = time.time):
        self._clock = clock
        self._owners: dict[str, dict[str, Upload]] = {}
        self._lock = Lock()

    def add(self, owner: str, title: str, size: str, passages: list[Passage], vectors: np.ndarray | None) -> Upload:
        with self._lock:
            self._forget_old()
            self._check_room(owner, len(passages))
            upload = Upload(
                passages[0].document_id, title, size, passages, self._clock() + LIFETIME_SECONDS,
                embedded=vectors is not None, vectors=vectors,
            )
            self._owners.setdefault(owner_hash(owner), {})[upload.id] = upload
            return upload

    def check_room(self, owner: str, passages: int = 1) -> None:
        """Called before the paid work starts; add() checks again."""
        with self._lock:
            self._forget_old()
            self._check_room(owner, passages)

    def index(self, owner: str, mine: list[Upload]) -> PassageIndex:
        return PassageIndex(
            [p for upload in mine for p in upload.passages],
            np.concatenate([upload.vectors for upload in mine]),
        )

    def list(self, owner: str) -> list[Upload]:
        with self._lock:
            self._forget_old()
            return [*self._owners.get(owner_hash(owner), {}).values()]

    def save_vectors(self, owner: str, upload: Upload, vectors: np.ndarray) -> None:
        with self._lock:
            upload.vectors, upload.embedded = vectors, True

    def delete(self, owner: str, document_id: str) -> bool:
        with self._lock:
            return self._owners.get(owner_hash(owner), {}).pop(document_id, None) is not None

    def forget_old(self) -> None:
        with self._lock:
            self._forget_old()

    def _check_room(self, owner: str, passages: int) -> None:
        if len(self._owners.get(owner_hash(owner), {})) >= MAX_FILES:
            raise UploadError("count")
        used = sum(len(u.passages) for uploads in self._owners.values() for u in uploads.values())
        if used + passages > MAX_TOTAL_PASSAGES:
            raise UploadError("full")

    def _forget_old(self) -> None:
        now = self._clock()
        for owner, uploads in [*self._owners.items()]:
            for upload in [u for u in uploads.values() if u.expires <= now]:
                del uploads[upload.id]
            if not uploads:
                del self._owners[owner]


def owner_hash(owner: str) -> str:
    return hashlib.sha256(owner.encode("utf-8", "replace")).hexdigest()
