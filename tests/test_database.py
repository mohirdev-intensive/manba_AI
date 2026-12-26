"""Uploaded documents in PostgreSQL. Needs TEST_DATABASE_URL: an empty database only for tests,
because they delete everything in it. Without it these tests are skipped, on GitHub never."""
import logging
import os
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlsplit

import numpy as np
import psycopg
import pytest
from fastapi.testclient import TestClient

from app import database as database_module
from app import main, uploads
from app.config import Settings
from app.database import DatabaseStore
from app.limits import RateLimiter
from app.llm import DIMENSIONS, Usage
from app.uploads import StorageError, UploadError, UploadStore, read_file

URL = os.environ.get("TEST_DATABASE_URL", "").strip()
NOBODY = "postgresql://user:maxfiy-parol@127.0.0.1:1/none"  # nothing listens there
TEXT = "Kutubxona dushanba kuni yopiq.\n\nKitob 14 kunga beriladi.".encode()
LONG = "\n".join(f"1.{n}. Band matni {n}." for n in range(1, uploads.FEW_PASSAGES + 2)).encode()


def place(url):
    """The same database behind Neon's pooler has "-pooler" in its host name."""
    parts = urlsplit(url)
    return (parts.hostname or "").replace("-pooler", ""), parts.port or 5432, parts.path


def test_the_live_database_is_recognised_in_every_spelling():
    direct = "postgresql://a:b@ep-x.eu.neon.tech/neondb?sslmode=require"
    assert place(direct) == place("postgresql://a:b@ep-x-pooler.eu.neon.tech:5432/neondb")
    assert place(direct) != place("postgresql://a:b@ep-x.eu.neon.tech/test")


def rows(table):
    with psycopg.connect(URL) as connection:
        return connection.execute(f"SELECT count(*) FROM {table}").fetchone()[0]


@pytest.fixture
def database():
    if not URL:
        if os.environ.get("CI"):
            pytest.fail("TEST_DATABASE_URL is missing")
        pytest.skip("TEST_DATABASE_URL is empty")
    live = os.environ.get("DATABASE_URL", "").strip()
    if live and place(live) == place(URL):
        pytest.fail("TEST_DATABASE_URL points to the live database, and tests delete everything")
    if "test" not in urlsplit(URL).path:
        pytest.fail('the name of the test database must contain "test"')
    DatabaseStore(URL).forget_old()  # creates the tables
    with psycopg.connect(URL) as connection:
        connection.execute("TRUNCATE documents CASCADE")
    return URL


class Clock:
    now = 1_800_000_000.0

    def __call__(self):
        return self.now


def keep(store, owner="egasi", name="a.txt", data=TEXT, vectors=None):
    passages, size = read_file(name, data)
    return store.add(owner, name, size, passages, vectors)


def test_a_document_survives_a_restart(database):
    before = keep(DatabaseStore(database), vectors=np.ones((1, DIMENSIONS), dtype=np.float32))
    [after] = DatabaseStore(database).list("egasi")  # a new store is what a new server starts with
    assert (after.id, after.title, after.size, after.passages) == (before.id, before.title, before.size, before.passages)
    assert after.passages[0].place == "1–3-qator"
    assert after.embedded and after.expires == pytest.approx(before.expires)


def test_a_stranger_cannot_list_search_change_or_delete(database):
    store = DatabaseStore(database)
    vector = np.ones(DIMENSIONS, dtype=np.float32)
    mine = keep(store, vectors=vector[None])
    assert store.list("begona") == [] and store.list("") == []
    assert store.index("begona", []).search("?", vector) == []
    store.save_vectors("begona", mine, -vector[None])
    assert store.delete("begona", mine.id) is False
    assert store.index("egasi", [mine]).search("?", vector) == mine.passages
    with psycopg.connect(database) as connection:
        [owner, same] = connection.execute("SELECT d.owner_hash, p.embedding <=> %s::vector < 0.001 FROM documents d, passages p", [str(vector.tolist())]).fetchone()
    assert "egasi" not in owner and same


def test_an_expired_document_is_hidden_at_once_and_then_deleted(database):
    clock = Clock()
    store = DatabaseStore(database, clock)
    vector = np.ones(DIMENSIONS, dtype=np.float32)
    old = keep(store, vectors=vector[None])
    clock.now += uploads.LIFETIME_SECONDS - 1
    new = keep(store, name="b.txt")
    assert [u.id for u in store.list("egasi")] == [old.id, new.id]

    clock.now += 1
    assert [u.id for u in store.list("egasi")] == [new.id]
    assert store.index("egasi", [old]).search("?", vector) == []
    assert rows("documents") == 2  # hidden, but still there

    store.forget_old()
    assert (rows("documents"), rows("passages")) == (1, 1)


def test_deleting_a_document_deletes_its_text(database):
    store = DatabaseStore(database)
    assert store.delete("egasi", keep(store).id) is True
    assert (rows("documents"), rows("passages")) == (0, 0)


def test_the_database_finds_the_same_passages_as_memory(database):
    vectors = np.random.default_rng(1).normal(size=(uploads.FEW_PASSAGES + 1, DIMENSIONS)).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    passages, size = read_file("uzun.txt", LONG)
    found = []
    for store in UploadStore(), DatabaseStore(database):
        upload = store.add("egasi", "uzun.txt", size, passages, None)
        assert not store.list("egasi")[0].embedded
        store.save_vectors("egasi", upload, vectors)
        assert store.list("egasi")[0].embedded
        found.append([p.id for p in store.index("egasi", store.list("egasi")).search("band", vectors[7])])
    assert found[0] == found[1]
    assert found[0][0] == passages[7].id and len(found[0]) == 5


def test_uploads_at_the_same_moment_cannot_pass_the_limit(database, monkeypatch):
    monkeypatch.setattr(database_module, "WAIT_SECONDS", 60)  # the test database may be far away
    store = DatabaseStore(database)

    def attempt(number):
        try:
            return bool(keep(store, name=f"{number}.txt"))
        except UploadError:
            return False

    with ThreadPoolExecutor(8) as pool:
        assert sum(pool.map(attempt, range(8))) == uploads.MAX_FILES
    assert rows("documents") == uploads.MAX_FILES


def test_the_total_limit_counts_everyone(database, monkeypatch):
    monkeypatch.setattr("app.database.MAX_TOTAL_PASSAGES", 1)
    store = DatabaseStore(database)
    keep(store)
    with pytest.raises(UploadError) as error:
        store.check_room("boshqa")
    assert error.value.code == "full"


def test_characters_the_database_refuses_are_dropped(database):
    store = DatabaseStore(database)
    passages, size = read_file("a.txt", TEXT)
    odd = [type(passages[0])(**{**vars(passages[0]), "text": "a\x00b\ud800c'; DROP TABLE passages; --"})]
    store.add("egasi", "a.txt", size, odd, None)
    assert store.list("egasi")[0].passages[0].text == "abc'; DROP TABLE passages; --"
    assert store.delete("egasi", "\x00") is False


class FakeModel:
    def embed_query(self, question):
        return np.ones(DIMENSIONS, dtype=np.float32)

    def embed_documents(self, items):
        return np.ones((len(items), DIMENSIONS), dtype=np.float32)

    def generate_json(self, instructions, content, schema):
        return {"status": "not_found", "answer": "", "sources": []}, Usage(1, 1)


@pytest.fixture
def client(monkeypatch):
    main.app.dependency_overrides[main.model_or_503] = FakeModel
    yield TestClient(main.app)
    main.app.dependency_overrides.clear()


def send(client, name, data):
    return client.post("/api/uploads", content=data, headers={"X-File-Name": quote(name), "X-Consent": "yes"})


def test_the_site_works_over_the_database(database, client, monkeypatch):
    monkeypatch.setattr(main, "uploads", DatabaseStore(database))
    document = send(client, "uzun.txt", LONG).json()["id"]
    send(client, "qisqa.txt", TEXT)

    monkeypatch.setattr(main, "uploads", DatabaseStore(database))  # the server restarts
    assert [d["title"] for d in client.get("/api/uploads").json()] == ["uzun.txt", "qisqa.txt"]
    assert client.get(f"/api/documents/{document}").status_code == 200
    assert client.post("/api/ask", json={"question": "Nima?!", "collection": "mine"}).status_code == 200
    assert TestClient(main.app).get(f"/api/documents/{document}").status_code == 404
    assert client.delete(f"/api/uploads/{document}").status_code == 200


def test_without_the_database_only_uploads_stop(client, monkeypatch, caplog):
    monkeypatch.setattr(main, "uploads", DatabaseStore(NOBODY))
    assert client.get("/health").status_code == 200  # and it never asks the database
    assert client.get("/api/uploads").json() == []  # nor does a first visit
    failed = client.get("/api/uploads")
    assert failed.status_code == 503 and "bazasi" in failed.json()["detail"]
    assert send(client, "a.txt", TEXT).status_code == 503
    assert client.post("/api/ask", json={"question": "Nima?!", "collection": "sample"}).status_code == 200
    assert client.get(f"/api/documents/{main.passages[0].document_id}").status_code == 200
    assert "maxfiy-parol" not in caplog.text


def test_a_hanging_database_keeps_only_a_few_threads(monkeypatch):
    """It accepts connections and never answers. All pages share about 40 threads."""
    monkeypatch.setitem(database_module.CONNECTION, "connect_timeout", 5)
    monkeypatch.setattr(database_module, "WAIT_SECONDS", 0.2)
    with socket.create_server(("127.0.0.1", 0)) as silent, ThreadPoolExecutor(20) as pool:
        store = DatabaseStore(f"postgresql://u:p@127.0.0.1:{silent.getsockname()[1]}/none")
        waiting = [pool.submit(store.list, "egasi") for _ in range(20)]
        time.sleep(2)
        assert sum(not one.done() for one in waiting) == database_module.MAX_CONNECTIONS
        assert all(isinstance(one.exception(), StorageError) for one in waiting)


def test_the_database_error_text_stays_out_of_the_log(monkeypatch, caplog):
    def fail(*_, **__):
        raise psycopg.OperationalError("maxfiy matn va parol")

    monkeypatch.setattr(psycopg, "connect", fail)
    with caplog.at_level(logging.DEBUG), pytest.raises(StorageError) as error:
        DatabaseStore(NOBODY).list("egasi")
    assert "OperationalError" in caplog.text and "maxfiy" not in caplog.text
    assert "maxfiy" not in str(error.value)


def test_reading_is_limited_and_a_made_up_id_does_not_reach_the_database(client, monkeypatch):
    class Asleep(UploadStore):
        def list(self, owner):
            raise AssertionError("the database was asked")

    monkeypatch.setattr(main, "uploads", Asleep())
    assert client.get("/api/documents/yoq").status_code == 404
    monkeypatch.setattr(main, "reads_per_client", RateLimiter(1))
    assert [client.get("/api/documents/yoq").status_code for _ in range(2)] == [404, 429]


def test_the_server_starts_without_the_database_and_cleans_when_it_can(monkeypatch):
    calls = []

    class Store(UploadStore):
        def forget_old(self):
            calls.append(1)
            raise StorageError

    monkeypatch.setattr(main, "uploads", Store())
    monkeypatch.setattr(main, "CLEAN_EVERY_SECONDS", 0.01)
    with TestClient(main.app) as client:
        for _ in range(20):
            assert client.get("/health").status_code == 200
    assert len(calls) > 1  # a failure does not end the hourly cleaning


def test_the_database_address_is_not_printed():
    assert "maxfiy-parol" not in repr(Settings(database_url=NOBODY))
