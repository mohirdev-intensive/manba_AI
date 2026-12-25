"""Every Uzbek text a visitor can see has a Russian and an English translation."""
import ast
import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

from app.config import COLLECTION, STATIC
from app.uploads import MESSAGES

NOT_TRANSLATED = {"manba_AI", "UZ", "RU", "EN"}
PLACEHOLDER = re.compile(r"\{\w+\}")


def translations() -> dict[str, dict[str, str]]:
    return json.loads((STATIC / "texts.js").read_text(encoding="utf-8").removeprefix("export default "))


class PageTexts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.texts, self._tag = set(), ""

    def handle_starttag(self, tag, attrs):
        self._tag = tag
        self.texts |= {v for k, v in attrs if k in ("aria-label", "title", "placeholder") and v}

    def handle_data(self, data):
        if self._tag != "noscript" and data.strip():
            self.texts.add(data.strip())

    def handle_endtag(self, tag):
        self._tag = ""


def page_texts() -> set[str]:
    page = PageTexts()
    page.feed((STATIC / "index.html").read_text(encoding="utf-8"))
    noscript = {"Sahifa ishlashi uchun JavaScript kerak."}  # shown only when nothing can translate it
    return page.texts - NOT_TRANSLATED - noscript


def script_texts() -> set[str]:
    """Every double-quoted text that looks like a sentence, a label or a pattern."""
    found = set()
    for name in ("app.js", "language.js"):
        code = re.sub(r"^\s*//.*$|\s//\s.*$|^import.*$", "", (STATIC / name).read_text(encoding="utf-8"), flags=re.M)
        for quoted in re.findall(r'"(?:[^"\\\n]|\\.)*"', code):
            text = json.loads(quoted)
            if re.search(r"^[A-Z\"].*[a-z]|\{n\}", text) and not re.match(r"[A-Z][\w-]*$", text):
                found.add(text)
        found |= set(re.findall(r'\bt\("([^"\\]+)"', code))
    return found - {"{n}"}  # the placeholder itself, in language.js


def server_texts() -> set[str]:
    code = ast.parse((STATIC.parent / "main.py").read_text(encoding="utf-8"))
    found = {MESSAGES[key] for key in MESSAGES} | {json.loads(COLLECTION.read_text(encoding="utf-8"))["note"]}
    for node in ast.walk(code):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "HTTPException":
            if isinstance(node.args[1], ast.Constant):
                found.add(node.args[1].value)
        if isinstance(node, ast.Dict):
            found |= {
                v.value for k, v in zip(node.keys, node.values)
                if isinstance(k, ast.Constant) and k.value == "detail" and isinstance(v, ast.Constant)
            }
    return found


@pytest.mark.parametrize("language", ["ru", "en"])
def test_every_text_is_translated(language):
    texts = page_texts() | script_texts() | server_texts()
    assert len(texts) > 80  # the search itself works
    assert texts - translations()[language].keys() == set()


def test_translations_keep_the_numbers_and_have_no_leftovers():
    texts = page_texts() | script_texts() | server_texts()
    for language, pairs in translations().items():
        for uzbek, translated in pairs.items():
            assert sorted(PLACEHOLDER.findall(uzbek)) == sorted(PLACEHOLDER.findall(translated)), uzbek
        unused = pairs.keys() - texts
        assert unused == set(), language
