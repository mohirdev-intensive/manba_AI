"""Visitors' own documents in PostgreSQL, so a server restart does not lose them.

Every query names the owner and the deadline: another person's document or an expired one
never leaves the database, even before it is deleted.
"""
import logging
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from threading import BoundedSemaphore

import numpy as np
import psycopg

from app.chunking import Passage
from app.llm import DIMENSIONS
from app.uploads import (
    LIFETIME_SECONDS, MAX_FILES, MAX_TOTAL_PASSAGES, StorageError, Upload, UploadError, owner_hash,
)

logger = logging.getLogger("uvicorn.error")

SCHEMA = f"""
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS documents (
  id          text PRIMARY KEY,
  owner_hash  text NOT NULL,
  title       text NOT NULL,
  size        text NOT NULL,
  expires_at  timestamptz NOT NULL
);
CREATE INDEX IF NOT EXISTS documents_owner ON documents (owner_hash);
CREATE INDEX IF NOT EXISTS documents_expiry ON documents (expires_at);
CREATE TABLE IF NOT EXISTS passages (
  document_id text NOT NULL REFERENCES documents (id) ON DELETE CASCADE,
  number      integer NOT NULL,
  section     text NOT NULL,
  place       text NOT NULL,
  text        text NOT NULL,
  embedding   vector({DIMENSIONS}),
  PRIMARY KEY (document_id, number)
);
"""
# All pages share about 40 worker threads. When the database hangs, at most this many wait for it
# and the rest are refused after a second, so the site itself stays open.
MAX_CONNECTIONS = 5
WAIT_SECONDS = 1.0
CONNECTION = {
    "connect_timeout": 5,  # for each of the three addresses Neon has; usually it takes under a second
    "prepare_threshold": None,  # Neon's pooler gives each transaction another session
    # Notice a connection that died silently: without these Linux waits about 15 minutes.
    "tcp_user_timeout": 15_000, "keepalives_idle": 10, "keepalives_interval": 5, "keepalives_count": 3,
}
# Any fixed number: whoever holds it is the only one creating tables or adding a document.
WRITE_LOCK = 1_100
MINE = "d.owner_hash = %(owner)s AND d.expires_at > to_timestamp(%(now)s)"
PASSAGE = "p.document_id, d.title, p.number, p.section, p.place, p.text"


class DatabaseStore:
    """The same methods as UploadStore. It connects only when a visitor needs it, because an open
    page or a health check must not keep a free database awake all month."""

    def __init__(self, url: str, clock: Callable[[], float] = time.time):
        self._url = url
        self._clock = clock
        self._ready = False
        self._free = BoundedSemaphore(MAX_CONNECTIONS)

    @contextmanager
    def _transaction(self) -> Iterator[psycopg.Connection]:
        if not self._free.acquire(timeout=WAIT_SECONDS):
            logger.error("database: every connection is busy")
            raise StorageError
        try:
            with psycopg.connect(self._url, **CONNECTION) as connection:
                connection.execute("SET LOCAL statement_timeout = '10s'")
                if not self._ready:
                    connection.execute("SELECT pg_advisory_xact_lock(%s)", [WRITE_LOCK])
                    connection.execute(SCHEMA)
                yield connection
            self._ready = True
        except psycopg.Error as error:
            # Only the kind of error: its text may hold the address or a visitor's words.
            logger.error("database: %s %s", type(error).__name__, error.sqlstate or "")
            raise StorageError from None
        finally:
            self._free.release()

    def _mine(self, owner: str, **more: object) -> dict[str, object]:
        return {"owner": owner_hash(owner), "now": self._clock(), **more}

    def add(
        self, owner: str, title: str, size: str, passages: list[Passage], vectors: np.ndarray | None
    ) -> Upload:
        upload = Upload(
            passages[0].document_id, title, size, passages, self._clock() + LIFETIME_SECONDS,
            embedded=vectors is not None,
        )
        with self._transaction() as connection:
            # Two uploads at once would both see room for the last file.
            connection.execute("SELECT pg_advisory_xact_lock(%s)", [WRITE_LOCK])
            self._check_room(connection, owner, len(passages))
            connection.execute(
                "INSERT INTO documents VALUES (%s, %s, %s, %s, to_timestamp(%s))",
                [upload.id, owner_hash(owner), _clean(title), size, upload.expires],
            )
            connection.execute(
                """INSERT INTO passages
                SELECT %s, number, section, place, text, embedding::vector
                FROM unnest(%s::int[], %s::text[], %s::text[], %s::text[], %s::text[])
                  AS t (number, section, place, text, embedding)""",
                [
                    upload.id,
                    [int(p.clause) for p in passages],
                    [_clean(p.section) for p in passages],
                    [_clean(p.place) for p in passages],
                    [_clean(p.text) for p in passages],
                    [None] * len(passages) if vectors is None else [_vector(v) for v in vectors],
                ],
            )
        return upload

    def check_room(self, owner: str, passages: int = 1) -> None:
        with self._transaction() as connection:
            self._check_room(connection, owner, passages)

    def _check_room(self, connection: psycopg.Connection, owner: str, passages: int) -> None:
        self._delete_old(connection)
        files, used = connection.execute(
            """SELECT (SELECT count(*) FROM documents WHERE owner_hash = %s),
                      (SELECT count(*) FROM passages)""",
            [owner_hash(owner)],
        ).fetchone()
        if files >= MAX_FILES:
            raise UploadError("count")
        if used + passages > MAX_TOTAL_PASSAGES:
            raise UploadError("full")

    def index(self, owner: str, mine: list[Upload]) -> "DatabaseIndex":
        return DatabaseIndex(self, owner)

    def search(self, owner: str, vector: np.ndarray, limit: int) -> list[Passage]:
        """Exact search: one visitor has a few hundred passages at most, so no vector index."""
        with self._transaction() as connection:
            rows = connection.execute(
                f"""SELECT {PASSAGE} FROM documents d JOIN passages p ON p.document_id = d.id
                WHERE {MINE} AND p.embedding IS NOT NULL
                ORDER BY p.embedding <=> %(vector)s::vector, d.expires_at, d.id, p.number
                LIMIT %(limit)s""",
                self._mine(owner, vector=_vector(vector), limit=limit),
            ).fetchall()
        return [_passage(row) for row in rows]

    def list(self, owner: str) -> list[Upload]:
        if not owner:
            return []  # a visitor without a cookie has no documents: no reason to wake the database
        with self._transaction() as connection:
            rows = connection.execute(
                f"""SELECT {PASSAGE}, d.size, extract(epoch FROM d.expires_at)::float8,
                  p.embedding IS NOT NULL
                FROM documents d JOIN passages p ON p.document_id = d.id
                WHERE {MINE} ORDER BY d.expires_at, d.id, p.number""",
                self._mine(owner),
            ).fetchall()
        found: dict[str, Upload] = {}
        for *columns, size, expires, embedded in rows:
            passage = _passage(columns)
            upload = found.setdefault(
                passage.document_id,
                Upload(passage.document_id, passage.document_title, size, [], expires, embedded),
            )
            upload.passages.append(passage)
        return [*found.values()]

    def save_vectors(self, owner: str, upload: Upload, vectors: np.ndarray) -> None:
        with self._transaction() as connection:
            connection.execute(
                f"""UPDATE passages p SET embedding = t.embedding::vector
                FROM unnest(%(numbers)s::int[], %(vectors)s::text[]) AS t (number, embedding),
                  documents d
                WHERE p.document_id = %(id)s AND p.number = t.number
                  AND d.id = p.document_id AND {MINE}""",
                self._mine(
                    owner,
                    id=upload.id,
                    numbers=[int(p.clause) for p in upload.passages],
                    vectors=[_vector(v) for v in vectors],
                ),
            )

    def delete(self, owner: str, document_id: str) -> bool:
        with self._transaction() as connection:
            done = connection.execute(
                f"DELETE FROM documents d WHERE d.id = %(id)s AND {MINE}",
                self._mine(owner, id=_clean(document_id)),
            )
            return done.rowcount > 0

    def forget_old(self) -> None:
        with self._transaction() as connection:
            self._delete_old(connection)

    def _delete_old(self, connection: psycopg.Connection) -> None:
        connection.execute(
            "DELETE FROM documents WHERE expires_at <= to_timestamp(%s)", [self._clock()]
        )


@dataclass(frozen=True)
class DatabaseIndex:
    """What answer_question() needs: a search in one owner's passages."""

    store: DatabaseStore
    owner: str

    def search(self, question: str, vector: np.ndarray, limit: int = 5) -> list[Passage]:
        return self.store.search(self.owner, vector, limit)


def _passage(row) -> Passage:
    document_id, title, number, section, place, text = row
    return Passage(
        id=f"{document_id}#{number}",
        document_id=document_id,
        document_title=title,
        effective_date="",
        section=section,
        clause=str(number),
        text=text,
        place=place,
    )


def _vector(values: np.ndarray) -> str:
    return "[" + ",".join(map(str, values.tolist())) + "]"


def _clean(text: str) -> str:
    """PostgreSQL text cannot hold a zero byte or half of a surrogate pair; PDFs sometimes do."""
    return text.replace("\x00", "").encode("utf-8", "ignore").decode()
