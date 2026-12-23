"""Read the text of one uploaded file. Runs as a separate process: python app/extract.py pdf

A broken or hostile file can then crash, hang or eat memory only here, not in the web server.
The file comes in on stdin, JSON goes out on stdout. This file must not import the app.
"""
import io
import json
import re
import sys
import zipfile

MAX_PAGES = 300
MAX_UNPACKED_BYTES = 60_000_000  # a small .docx can unpack to gigabytes
MEMORY_BYTES = 350_000_000
CPU_SECONDS = 25
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff]")


class Unreadable(Exception):
    """The argument is a code the web server turns into a message."""


def read_pdf(data: bytes) -> tuple[list[dict], str]:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted and not reader.decrypt(""):
        raise Unreadable("encrypted")
    if len(reader.pages) > MAX_PAGES:
        raise Unreadable("too_long")
    blocks = []
    for number, page in enumerate(reader.pages, start=1):
        for line in page.extract_text().splitlines():
            blocks.append({"group": f"p{number}", "place": f"{number}-sahifa", "section": "", "text": line})
    return blocks, f"{len(reader.pages)} sahifa"


def read_docx(data: bytes) -> tuple[list[dict], str]:
    from docx import Document
    from docx.table import Table

    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if sum(item.file_size for item in archive.infolist()) > MAX_UNPACKED_BYTES:
            raise Unreadable("too_long")
    blocks, section, sections, paragraph = [], "", 0, 0
    # Word files store no page numbers, so the place is the nearest heading.
    for item in Document(io.BytesIO(data)).iter_inner_content():
        if isinstance(item, Table):
            texts = [" | ".join(cell.text.strip() for cell in row.cells) for row in item.rows]
        else:
            text = item.text.strip()
            if not text:
                continue
            if (item.style.name or "").startswith("Heading"):
                section, sections = text, sections + 1
                continue
            texts = [text]
        for text in texts:
            paragraph += 1
            place = f"\"{section[:80]}\" bo'limi" if section else f"{paragraph}-xatboshi"
            blocks.append({"group": f"s{sections}", "place": place, "section": section, "text": text})
    return blocks, f"{sections} bo'lim" if sections else f"{paragraph} xatboshi"


def read_txt(data: bytes) -> tuple[list[dict], str]:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1251", errors="replace")  # old Windows files in Russian
    parts = [part for part in re.split(r"\r?\n\s*\n", text) if part.strip()]
    blocks = [
        {"group": "", "place": f"{number}-xatboshi", "section": "", "text": part}
        for number, part in enumerate(parts, start=1)
    ]
    return blocks, f"{len(parts)} xatboshi"


def clean(blocks: list[dict]) -> list[dict]:
    result = []
    for block in blocks:
        text = " ".join(CONTROL.sub("", block["text"]).split())
        if text:
            result.append({**block, "text": text, "section": CONTROL.sub("", block["section"]),
                           "place": CONTROL.sub("", block["place"])})
    return result


def limit_resources() -> None:
    try:
        import resource
    except ImportError:
        return  # Windows: only the timeout of the parent protects us
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_BYTES, MEMORY_BYTES))
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_SECONDS, CPU_SECONDS))


def main() -> None:
    limit_resources()
    read = {"pdf": read_pdf, "docx": read_docx, "txt": read_txt}[sys.argv[1]]
    try:
        blocks, size = read(sys.stdin.buffer.read())
        blocks = clean(blocks)
        # A scanned page is a picture: there is a file, but no letters in it.
        if sum(len(block["text"]) for block in blocks) < 20:
            raise Unreadable("no_text")
        result = {"blocks": blocks, "size": size}
    except Unreadable as error:
        result = {"error": str(error)}
    except Exception:  # any file can be broken in a way nobody has seen yet
        result = {"error": "broken"}
    sys.stdout.write(json.dumps(result))


if __name__ == "__main__":
    main()
