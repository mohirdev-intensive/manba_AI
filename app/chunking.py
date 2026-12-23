"""Split a document into numbered passages, so every answer can cite an exact clause."""
import re
from dataclasses import dataclass
from pathlib import Path

DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
SECTION = re.compile(r"^(?:\d+-bo'lim\.|Раздел \d+\.)\s*(?P<title>.+)$")
CLAUSE = re.compile(r"^(?P<number>\d+(?:\.\d+)+)\.\s+(?P<text>.+)$")


@dataclass(frozen=True)
class Passage:
    id: str  # "02-tariflar#1.2", unique across all documents
    document_id: str
    document_title: str
    effective_date: str  # YYYY-MM-DD; needed when two documents disagree
    section: str
    clause: str
    text: str
    place: str = ""  # shown instead of the clause: "4-sahifa"

    @property
    def search_text(self) -> str:
        """The clause with its headings: "term: 12 months" alone does not say of what."""
        return f"{self.document_title}. {self.section}. {self.text}"


def split_document(document_id: str, content: str) -> list[Passage]:
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    title, effective_date, body = _read_header(document_id, lines)

    section = ""
    clauses: list[dict[str, str]] = []
    for line in body:
        if match := SECTION.match(line):
            section = match["title"]
        elif match := CLAUSE.match(line):
            clauses.append({"section": section, "clause": match["number"], "text": match["text"]})
        elif clauses:
            clauses[-1]["text"] += " " + line  # a clause that continues on the next line
        else:
            raise ValueError(f"{document_id}: text before the first numbered clause: {line!r}")

    if not clauses:
        raise ValueError(f"{document_id}: no numbered clauses found")
    numbers = [item["clause"] for item in clauses]
    if len(numbers) != len(set(numbers)):
        raise ValueError(f"{document_id}: a clause number is used twice")

    return [
        Passage(
            id=f"{document_id}#{item['clause']}",
            document_id=document_id,
            document_title=title,
            effective_date=effective_date,
            **item,
        )
        for item in clauses
    ]


def load_folder(folder: Path) -> list[Passage]:
    passages: list[Passage] = []
    for path in sorted(folder.glob("*.txt")):
        passages += split_document(path.stem, path.read_text(encoding="utf-8"))
    return passages


def _read_header(document_id: str, lines: list[str]) -> tuple[str, str, list[str]]:
    """The title is the line above the one with the effective date."""
    for index, line in enumerate(lines):
        if CLAUSE.match(line):
            break
        if index and (match := DATE.search(line)):
            return lines[index - 1], match[0], lines[index + 1 :]
    raise ValueError(f"{document_id}: no title and effective date above the first clause")
