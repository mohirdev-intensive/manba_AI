"""Which language to answer in, and whether an answer really is in that language.

Decided by code: the model sometimes followed the language of the passages, or left a few of
their words in its answer.
"""
import re
from typing import Literal

Language = Literal["uz", "ru", "en"]

CYRILLIC = re.compile("[\u0400-\u04ff]")
LATIN = re.compile("[A-Za-z]")
UZBEK_CYRILLIC = re.compile("[ўқғҳ]", re.IGNORECASE)  # letters Russian does not have
WORD = re.compile(r"[^\W\d_]+(?:['’‘ʻʼ`][^\W\d_]+)*")
# Words that are common in one language and do not exist in the other.
ENGLISH = set(
    "the what how is are was does did can could will would should which when where who why whose"
    " my your you we they it its of for from with without and or if not no an this that there"
    " have has get much many long after before between within must may".split()
)
UZBEK = set(
    "va bilan uchun qancha necha nechta nima nimalar qanday qachon qaysi qayer qayerda kim kerak"
    " mumkin emas yo'q bor bu shu agar ham yoki bir mijoz bo'lsa bo'ladi beriladi olinadi kun"
    " keyin oldin gacha hujjat hujjatlarda".split()
)
NAMES: dict[Language, str] = {
    "uz": "Uzbek, Latin script",
    "ru": "Russian, Cyrillic script",
    "en": "English",
}


def _english_score(text: str) -> int:
    """Above zero: English. Below zero: Uzbek. Zero: too short to tell."""
    words = [re.sub("[’‘ʻʼ`]", "'", word) for word in WORD.findall(text.lower())]
    return sum(w in ENGLISH for w in words) - sum(w in UZBEK for w in words)


def language_of(text: str) -> Language:
    """Uzbek in Cyrillic is Uzbek too; its answer comes in Latin script. Uzbek when unsure."""
    if CYRILLIC.search(text):
        return "uz" if UZBEK_CYRILLIC.search(text) else "ru"
    return "en" if _english_score(text) > 0 else "uz"


def foreign_words(text: str, language: Language, titles: list[str]) -> list[str]:
    """Words in the wrong script. Document titles, names and abbreviations (SMS, Visa) are fine."""
    for title in sorted(titles, key=len, reverse=True):
        text = re.sub(re.escape(title), " ", text, flags=re.IGNORECASE)
    wrong, right = (LATIN, CYRILLIC) if language == "ru" else (CYRILLIC, LATIN)
    return [
        word
        for word in WORD.findall(text)
        if wrong.search(word) and len(word) > 1 and (word[0].islower() or right.search(word))
    ]


def is_clean(text: str, language: Language, titles: list[str]) -> bool:
    if foreign_words(text, language, titles):
        return False
    # Uzbek and English share a script, so there the words decide.
    score = _english_score(text)
    return score >= 0 if language == "en" else score <= 0 if language == "uz" else True
