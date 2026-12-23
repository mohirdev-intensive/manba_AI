"""Read the text of one uploaded file. Runs as a separate process: python app/extract.py pdf

A broken or hostile file can then crash, hang or eat memory only here, not in the web server.
The file comes in on stdin, JSON goes out on stdout. This file must not import the app.
Reading stops as soon as the file is known to be too long, so a huge file costs no more than
the longest accepted one.
"""
import io
import json
import re
import sys
import zipfile
from collections.abc import Iterator

MAX_CHARACTERS = 81_000  # about 30 pages; app/uploads.py makes at most 90 passages of 900
MAX_BLOCKS = 3_000
MAX_PAGES = 300
MAX_PARAGRAPHS = 10_000  # empty ones take time too
MAX_HEADING = 200  # a heading is repeated in every passage under it
MAX_UNPACKED_BYTES = 60_000_000  # a small .docx can unpack to gigabytes
MEMORY_BYTES = 300_000_000
CPU_SECONDS = 15
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff]")

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
FALLBACK = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"


class Unreadable(Exception):
    """The argument is a code the web server turns into a message."""


def block(text: str, group: str = "", place: str = "", section: str = "", number: int = 0) -> dict:
    """number: of a line or paragraph; the server joins neighbours into a range, "3–5-qator"."""
    return {"group": group, "place": place, "section": section, "number": number, "text": text}


def read_pdf(data: bytes) -> Iterator[dict]:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted and not reader.decrypt(""):
        raise Unreadable("encrypted")
    if len(reader.pages) > MAX_PAGES:
        raise Unreadable("too_long")
    for number, page in enumerate(reader.pages, start=1):
        for line in page.extract_text().splitlines():
            yield block(line, group=f"p{number}", place=f"{number}-sahifa")
    return f"{len(reader.pages)} sahifa"


def read_docx(data: bytes) -> Iterator[dict]:
    from docx import Document

    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if sum(item.file_size for item in archive.infolist()) > MAX_UNPACKED_BYTES:
            raise Unreadable("too_long")
    document = Document(io.BytesIO(data))
    headings = {style.style_id for style in document.styles if (style.name or "").startswith("Heading")}

    # Word files store no page numbers, so the place is the nearest heading.
    section, sections, paragraph, waiting = "", 0, 0, False

    def under_heading(text: str) -> dict:
        place = f"\"{section[:80]}\" bo'limi" if section else "xatboshi"
        return block(text, f"s{sections}", place, section, 0 if section else paragraph)

    for count, item in enumerate(_word_items(document.element.body)):
        if count > MAX_PARAGRAPHS:
            raise Unreadable("too_long")
        text = item if isinstance(item, str) else _word_text(item)
        if not text.strip():
            continue
        style = None if isinstance(item, str) else item.find(f"{W}pPr/{W}pStyle")
        if style is not None and style.get(f"{W}val") in headings:
            if waiting:
                yield under_heading(section)  # a heading with nothing under it is text itself
            section, sections, waiting = " ".join(text.split())[:MAX_HEADING], sections + 1, True
            if len(text) > MAX_HEADING:
                yield under_heading(text)
            continue
        paragraph, waiting = paragraph + 1, False
        yield under_heading(text)
    if waiting:
        yield under_heading(section)
    return f"{sections} bo'lim" if sections else f"{paragraph} xatboshi"


def _word_items(parent) -> Iterator:
    """Paragraphs, and table rows as text, also inside form fields (w:sdt)."""
    for child in parent:
        if child.tag == f"{W}p":
            yield child
        elif child.tag == f"{W}tbl":
            for row in _children(child, "tr"):
                yield " | ".join(" ".join(_word_text(cell).split()) for cell in _children(row, "tc"))
        elif child.tag in (f"{W}sdt", f"{W}sdtContent", f"{W}ins", f"{W}customXml"):
            yield from _word_items(child)


def _children(parent, name: str) -> Iterator:
    for child in parent:
        if child.tag == f"{W}{name}":
            yield child
        elif child.tag in (f"{W}sdt", f"{W}sdtContent", f"{W}ins"):
            yield from _children(child, name)


def _word_text(element) -> str:
    """The text as it reads with all changes accepted: inserted text counts, removed does not."""
    parts, stack = [], [element]
    while stack:
        node = stack.pop()
        if node.tag in (f"{W}moveFrom", f"{W}del", f"{W}pPr", FALLBACK):
            continue
        if node.tag == f"{W}t":
            parts.append(node.text or "")
        elif node.tag in (f"{W}tab", f"{W}br", f"{W}cr"):
            parts.append(" ")
        elif node.tag == f"{W}p" and parts:
            parts.append(" ")
        stack.extend(reversed(node))
    return "".join(parts)


def read_txt(data: bytes) -> Iterator[dict]:
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        text = data.decode("utf-16", errors="replace")  # "Unicode" in Notepad
    else:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("cp1251", errors="replace")  # old Windows files in Russian
    number = 0
    for number, line in enumerate(io.StringIO(text), start=1):
        yield block(line, place="qator", number=number)
    return f"{number} qator"


def collect(blocks: Iterator[dict]) -> dict:
    result, characters = [], 0
    while True:
        try:
            item = next(blocks)
        except StopIteration as end:
            size = end.value
            break
        text = " ".join(CONTROL.sub("", item["text"]).split())
        if not text:
            continue
        characters += len(text)
        if characters > MAX_CHARACTERS or len(result) >= MAX_BLOCKS:
            raise Unreadable("too_long")
        item.update(text=text, section=CONTROL.sub("", item["section"]), place=CONTROL.sub("", item["place"]))
        result.append(item)
    # A scanned page is a picture: there is a file, but no letters in it.
    if characters < 20:
        raise Unreadable("no_text")
    return {"blocks": result, "size": size}


def limit_resources() -> None:
    try:
        import os
        import resource
    except ImportError:
        return  # Windows: only the timeout of the parent protects us
    os.nice(10)  # visitors' pages come first
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_BYTES, MEMORY_BYTES))
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_SECONDS, CPU_SECONDS))


def main() -> None:
    limit_resources()
    read = {"pdf": read_pdf, "docx": read_docx, "txt": read_txt}[sys.argv[1]]
    try:
        result = collect(read(sys.stdin.buffer.read()))
    except Unreadable as error:
        result = {"error": str(error)}
    except Exception:  # any file can be broken in a way nobody has seen yet
        result = {"error": "broken"}
    sys.stdout.write(json.dumps(result))


if __name__ == "__main__":
    main()
