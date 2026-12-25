import io
import json
import time
import zipfile
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app import main, uploads
from app.config import SAMPLE_FILES, Settings
from app.limits import DailyBudget, RateLimiter
from app.llm import DIMENSIONS, LLMError, Usage
from app.uploads import UploadError, UploadStore, clean_title, read_file

# More passages than fit in one question, so this file has to be embedded.
LONG = "\n".join(f"1.{n}. Band matni." for n in range(1, uploads.FEW_PASSAGES + 2)).encode()
FILES = Path(__file__).parent / "files"  # invented documents
PDF = (SAMPLE_FILES / "ijara-shartnomasi.pdf").read_bytes()
DOCX = (SAMPLE_FILES / "bino-qoidalari.docx").read_bytes()
TEXT = "Kutubxona dushanba kuni yopiq.\n\nKitob 14 kunga beriladi.".encode()


class FakeModel:
    """Cites the first passage it is given."""

    def embed_query(self, question):
        return np.ones(DIMENSIONS, dtype=np.float32)

    def embed_documents(self, items):
        return np.ones((len(items), DIMENSIONS), dtype=np.float32)

    def generate_json(self, instructions, content, schema):
        first = json.loads(content)["passages"][0]["id"]
        return {"status": "answered", "answer": "Javob.", "sources": [first]}, Usage(1, 1)


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    monkeypatch.setattr(main, "uploads", UploadStore())
    main.app.dependency_overrides[main.model_or_503] = FakeModel
    yield
    main.app.dependency_overrides.clear()


def send(client, name="qoida.txt", data=TEXT, consent="yes"):
    headers = {"X-File-Name": quote(name), "X-Consent": consent, "Content-Type": "application/octet-stream"}
    return client.post("/api/uploads", content=data, headers=headers)


def ask(client, collection="mine"):
    return client.post("/api/ask", json={"question": "Qachon yopiq?", "collection": collection})


def test_a_pdf_passage_knows_its_page():
    passages, size = read_file("a.pdf", PDF)
    assert size == "3 sahifa"
    assert next(p.place for p in passages if "5-sanasigacha" in p.text) == "2-sahifa"
    assert next(p.place for p in passages if "20:00" in p.text) == "3-sahifa"


def test_a_numbered_clause_is_its_own_passage():
    passages, _ = read_file("a.pdf", PDF)
    assert next(p.text for p in passages if "2.2." in p.text).startswith("2.2. Ijarachi")
    assert next(p.text for p in passages if "2.1." in p.text).startswith("2. To'lov tartibi")


def test_a_word_passage_knows_its_heading_and_tables_are_read():
    passages, size = read_file("a.docx", DOCX)
    assert size == "3 bo'lim"
    assert next(p.place for p in passages if "18:00" in p.text) == "\"Tinchlik vaqti\" bo'limi"
    assert any("Hovlidagi joy | 150 000 so'm" in p.text for p in passages)


@pytest.mark.parametrize("name, data, code", [
    ("skaner.pdf", (FILES / "skaner.pdf").read_bytes(), "no_text"),
    ("rasm.png", b"\x89PNG", "type"),
    ("yolgon.pdf", TEXT, "type"),
    ("buzuq.pdf", b"%PDF-1.7 broken", "broken"),
    ("boshqa.docx", b"PK\x03\x04 broken", "broken"),
    ("bosh.txt", b"", "size"),
    ("katta.txt", b"a" * 10_000_001, "size"),
    ("uzun.txt", b"So'z bilan gap. " * 8_000, "too_long"),
])
def test_unusable_files_are_refused_with_a_reason(name, data, code):
    with pytest.raises(UploadError) as failure:
        read_file(name, data)
    assert failure.value.code == code


def test_a_zip_bomb_is_not_unpacked():
    bomb = io.BytesIO()
    with zipfile.ZipFile(bomb, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("word/document.xml", b"0" * 70_000_000)
    with pytest.raises(UploadError) as failure:
        read_file("bomba.docx", bomb.getvalue())
    assert failure.value.code == "too_long"


def word(*paragraphs):
    """A Word file whose body is the given XML."""
    source = zipfile.ZipFile(io.BytesIO(DOCX))
    file = io.BytesIO()
    with zipfile.ZipFile(file, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in source.namelist():
            content = source.read(name)
            if name == "word/document.xml":
                start = content.index(b"<w:body>") + len(b"<w:body>")
                content = content[:start] + "".join(paragraphs).encode() + b"</w:body></w:document>"
            archive.writestr(name, content)
    return file.getvalue()


def run(text):
    return f"<w:r><w:t>{text}</w:t></w:r>"


def heading(text):
    return f'<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>{run(text)}</w:p>'


def test_a_huge_heading_does_not_multiply_the_cost():
    paragraphs = [f"<w:p>{run(f'{n}. Qisqa xatboshi')}</w:p>" for n in range(60)]
    with pytest.raises(UploadError):
        read_file("a.docx", word(heading("A" * 200_000), *paragraphs))
    passages, _ = read_file("a.docx", word(heading("A" * 5_000), *paragraphs))
    assert max(len(p.section) for p in passages) == 200


def test_word_text_that_is_easy_to_miss_is_read():
    passages, _ = read_file("a.docx", word(
        f"<w:p>{run('Ijara haqi ')}<w:ins>{run('500 dollar')}</w:ins><w:del><w:r><w:delText>400</w:delText></w:r></w:del></w:p>",
        f"<w:sdt><w:sdtContent><w:p>{run('Shakldagi maydon')}</w:p></w:sdtContent></w:sdt>",
        heading("Muddat: 12 oy"),
        heading("Imzo"),
    ))
    text = " ".join(p.text for p in passages)
    assert "Ijara haqi 500 dollar" in text and "400" not in text
    assert "Shakldagi maydon" in text
    assert "Muddat: 12 oy" in text and "Imzo" in text


def test_joined_lines_show_a_range():
    passages, _ = read_file("a.txt", "\n".join(f"{n}-qatordagi gap." for n in range(1, 13)).encode())
    assert [p.place for p in passages] == ["1–12-qator"]
    clauses, _ = read_file("a.txt", b"1.1. Birinchi band.\n1.2. Ikkinchi band.")
    assert [p.place for p in clauses] == ["1-qator", "2-qator"]


def test_notepad_unicode_files_are_read():
    passages, _ = read_file("a.txt", "Kutubxona dushanba kuni yopiq.".encode("utf-16"))
    assert "dushanba" in passages[0].text


@pytest.mark.parametrize("data", [b"a\n\n" * 3_000_000, b"So'z bilan gap. " * 600_000])
def test_a_huge_text_file_is_refused_quickly(data):
    start = time.monotonic()
    with pytest.raises(UploadError) as failure:
        read_file("a.txt", data)
    assert failure.value.code == "too_long"
    assert time.monotonic() - start < 5


def test_a_file_that_never_finishes_is_stopped(monkeypatch):
    monkeypatch.setattr(uploads, "READ_TIMEOUT_SECONDS", 0.001)
    with pytest.raises(UploadError):
        read_file("a.pdf", PDF)


def test_no_text_is_lost_when_long_text_is_split():
    words = [f"soz{number}" for number in range(2_000)]
    passages, _ = read_file("a.txt", " ".join(words).encode())
    assert " ".join(p.text for p in passages).split() == words
    assert max(len(p.text) for p in passages) <= uploads.PASSAGE_LENGTH


def test_only_the_owner_sees_asks_and_deletes():
    owner, stranger = TestClient(main.app), TestClient(main.app)
    document = send(owner).json()["id"]
    assert ask(owner).json()["sources"][0]["place"] == "1–3-qator"
    assert owner.get(f"/api/documents/{document}").status_code == 200

    send(stranger, "boshqa.txt", b"Boshqa odamning hujjati shu yerda.")
    assert document not in str(stranger.get("/api/uploads").json())
    assert ask(stranger).json()["sources"][0]["document"] == "boshqa.txt"
    assert stranger.get(f"/api/documents/{document}").status_code == 404
    assert stranger.delete(f"/api/uploads/{document}").status_code == 404

    assert owner.delete(f"/api/uploads/{document}").status_code == 200
    assert ask(owner).status_code == 409


def test_collections_do_not_mix():
    client = TestClient(main.app)
    document = send(client).json()["id"]
    assert ask(client, "sample").json()["sources"][0]["document_id"] != document


def test_private_documents_stay_out_of_the_public_statistics():
    client = TestClient(main.app)
    send(client, "maxfiy-nom.txt")
    ask(client)
    summary = client.get("/api/stats").json()
    assert summary["total"] == 1
    assert "maxfiy" not in str(summary) and summary["documents"] == []


def test_the_owner_cookie_cannot_be_read_by_scripts_or_chosen_by_the_visitor():
    client = TestClient(main.app, cookies={main.OWNER_COOKIE: "oson"})
    cookie = send(client).headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=strict" in cookie
    assert "oson" not in cookie


def test_the_server_itself_checks_consent_the_code_and_the_switch(monkeypatch):
    client = TestClient(main.app)
    assert send(client, consent="").status_code == 400
    monkeypatch.setattr(main, "settings", Settings(uploads="off"))
    assert send(client).status_code == 403
    monkeypatch.setattr(main, "settings", Settings(access_code="sinov-kodi-uzun"))
    assert send(client).status_code == 401
    assert client.get("/api/uploads").json() == []


def test_the_cookie_exists_before_the_first_upload():
    """Otherwise two first uploads at once would get two owners, and one file would be lost."""
    client = TestClient(main.app)
    client.get("/api/uploads")
    before = client.cookies[main.OWNER_COOKIE]
    send(client)
    assert client.cookies[main.OWNER_COOKIE] == before


def test_dropping_the_cookie_does_not_lift_the_daily_limit(monkeypatch):
    monkeypatch.setattr(main, "uploads_per_client", RateLimiter(3))
    assert [send(TestClient(main.app)).status_code for _ in range(4)] == [200] * 3 + [429]


def test_a_second_file_is_refused_before_it_is_received():
    client = TestClient(main.app)
    assert main.reading.acquire(blocking=False)
    try:
        assert send(client).status_code == 503
    finally:
        main.reading.release()
    assert send(client).status_code == 200


def test_private_answers_are_not_cached():
    assert TestClient(main.app).get("/api/uploads").headers["cache-control"] == "no-store"


def test_on_the_free_tier_only_our_own_files_are_accepted(monkeypatch):
    monkeypatch.setattr(main, "settings", Settings(uploads="samples"))
    sent = []
    monkeypatch.setattr(FakeModel, "embed_documents", lambda self, items: sent.append(items) or np.ones((len(items), DIMENSIONS), dtype=np.float32))
    client = TestClient(main.app)

    assert send(client).status_code == 403
    assert send(client, "ijara-shartnomasi.pdf", PDF).status_code == 403
    assert sent == []

    added = client.post("/api/uploads/samples/ijara-shartnomasi.pdf")
    assert added.status_code == 200 and added.json()["size"] == "3 sahifa"
    assert client.post("/api/uploads/samples/ijara-shartnomasi.pdf").json() == added.json()
    assert len(client.get("/api/uploads").json()) == 1
    assert ask(client).json()["sources"][0]["place"] == "1-sahifa"
    assert sent == []
    assert TestClient(main.app).get("/api/uploads").json() == []


@pytest.mark.parametrize("name", ["files.json", "boshqa.pdf", "..%2F..%2FREADME.md", "..%5C..%5C.env"])
def test_a_sample_name_cannot_reach_other_files(name):
    assert TestClient(main.app).post(f"/api/uploads/samples/{name}").status_code in (404, 405)


def test_samples_follow_the_same_rules(monkeypatch):
    path = "/api/uploads/samples/bino-qoidalari.docx"
    monkeypatch.setattr(main, "settings", Settings(uploads="samples", access_code="uzun-maxfiy-kod"))
    assert TestClient(main.app).post(path).status_code == 401
    monkeypatch.setattr(main, "settings", Settings(uploads="off"))
    assert TestClient(main.app).post(path).status_code == 403


def refused(self, *_):
    raise LLMError("HTTP 403")


def test_samples_work_when_the_provider_refuses_embeddings(monkeypatch):
    monkeypatch.setattr(FakeModel, "embed_documents", refused)
    monkeypatch.setattr(FakeModel, "embed_query", refused)
    seen = []
    answer = FakeModel.generate_json
    monkeypatch.setattr(FakeModel, "generate_json", lambda self, rules, content, schema: seen.append(content) or answer(self, rules, content, schema))
    client = TestClient(main.app)
    assert send(client, "uzun.txt", LONG).status_code == 503  # a long file needs a search

    for file in main.sample_files:
        assert client.post(f"/api/uploads/samples/{file['name']}").status_code == 200
    assert ask(client).status_code == 200
    assert "5-sanasigacha" in seen[0] and "18:00" in seen[0]  # the model saw both files whole


def test_a_short_own_file_works_when_the_provider_refuses_embeddings(monkeypatch):
    monkeypatch.setattr(main, "settings", Settings(uploads="free"))
    monkeypatch.setattr(FakeModel, "embed_documents", refused)
    monkeypatch.setattr(FakeModel, "embed_query", refused)
    client = TestClient(main.app)
    assert send(client, consent="").status_code == 400  # the warning still has to be accepted
    assert send(client).status_code == 200
    assert ask(client).json()["sources"][0]["document"] == "qoida.txt"


def test_uploading_a_sample_is_free(monkeypatch):
    monkeypatch.setattr(main, "budget", DailyBudget(0))
    assert TestClient(main.app).post("/api/uploads/samples/bino-qoidalari.docx").status_code == 200


def test_many_passages_are_searched_and_a_sample_is_embedded_once(monkeypatch):
    embedded, seen = [], []
    monkeypatch.setattr(FakeModel, "embed_documents", lambda self, items: embedded.append(len(items)) or np.ones((len(items), DIMENSIONS), dtype=np.float32))
    answer = FakeModel.generate_json
    monkeypatch.setattr(FakeModel, "generate_json", lambda self, rules, content, schema: seen.append(len(json.loads(content)["passages"])) or answer(self, rules, content, schema))
    client = TestClient(main.app)
    client.post("/api/uploads/samples/bino-qoidalari.docx")
    clauses = uploads.FEW_PASSAGES - 4  # with the 4 of the sample: exactly the limit
    send(client, "a.txt", "\n".join(f"1.{n}. Band matni." for n in range(1, clauses + 1)).encode())
    assert ask(client).status_code == 200
    assert (embedded, seen) == ([], [uploads.FEW_PASSAGES])

    send(client, "b.txt")
    assert ask(client).status_code == ask(client).status_code == 200
    assert embedded == [4, clauses, 1]
    assert seen[1:] == [5, 5]


def test_every_listed_sample_can_be_read():
    for file in main.sample_files:
        assert read_file(file["name"], (SAMPLE_FILES / file["name"]).read_bytes())[0]


def test_a_sixth_file_is_refused():
    client = TestClient(main.app)
    assert [send(client, f"{n}.txt").status_code for n in range(6)] == [200] * 5 + [422]


def test_files_disappear_after_a_day():
    now = [0.0]
    store = UploadStore(clock=lambda: now[0])
    passages, size = read_file("a.txt", TEXT)
    store.add("egasi", "a.txt", size, passages, np.ones((len(passages), DIMENSIONS)))
    assert store.list("egasi")
    now[0] = uploads.LIFETIME_SECONDS
    assert store.list("egasi") == []


def test_a_failed_embedding_keeps_nothing_and_frees_the_place():
    class Failing(FakeModel):
        def embed_documents(self, items):
            raise LLMError("quota")

    main.app.dependency_overrides[main.model_or_503] = Failing
    client = TestClient(main.app)
    assert [send(client, data=LONG).status_code for _ in range(3)] == [503] * 3
    assert client.get("/api/uploads").json() == []


def test_file_names_are_cleaned():
    assert clean_title("C:\\Users\\me\\shartnoma.pdf") == "shartnoma.pdf"
    assert clean_title("../../a\u202efdp.exe\x00") == "afdp.exe"
