import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
DOCUMENTS = ROOT / "documents" / "namuna-bank"
SAMPLE_FILES = ROOT / "documents" / "namuna-fayllar"
COLLECTION = DOCUMENTS / "collection.json"
INDEX = ROOT / "index" / "namuna-bank.npz"
PROMPT = ROOT / "prompts" / "answer-v3.md"
STATIC = Path(__file__).parent / "static"


MIN_CODE_LENGTH = 12

# The free Gemini tier may use the text it is sent, so visitors must be told before they upload.
# "on": the paid tier is active. "free": own files on the free tier, with a warning to accept.
# "samples": only our invented files, the live site's default. "test": the developer's computer.
UploadMode = Literal["on", "free", "samples", "test", "off"]


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str = ""
    access_code: str = ""  # empty: anyone may ask
    daily_budget_usd: float = 0.30
    client_ip_header: str = ""  # set only behind a proxy that overwrites this header
    uploads: UploadMode = "test"
    secure_cookies: bool = False
    # Holds a password, so a printed Settings leaves it out. Empty: uploads stay in memory.
    database_url: str = field(default="", repr=False)

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv(ROOT / ".env")
        code = os.environ.get("ACCESS_CODE", "").strip()
        if code and (len(code) < MIN_CODE_LENGTH or not code.isascii()):
            raise ValueError(f"ACCESS_CODE needs at least {MIN_CODE_LENGTH} plain Latin characters")
        # RENDER is set by the host. A forgotten code must not open the site to everyone.
        if not code and os.environ.get("RENDER") and os.environ.get("PUBLIC_ACCESS") != "true":
            raise ValueError("Set ACCESS_CODE, or PUBLIC_ACCESS=true to let anyone ask")
        on_host = bool(os.environ.get("RENDER"))
        choice = os.environ.get("UPLOADS", "").strip()
        modes: dict[str, UploadMode] = {"paid": "on", "free": "free", "off": "off"}
        return cls(
            gemini_api_key=os.environ.get("GEMINI_API_KEY", "").strip(),
            access_code=code,
            daily_budget_usd=float(os.environ.get("DAILY_BUDGET_USD") or 0.30),
            client_ip_header=os.environ.get("CLIENT_IP_HEADER", "").strip(),
            uploads=modes.get(choice, "samples" if on_host else "test"),
            secure_cookies=on_host,
            database_url=os.environ.get("DATABASE_URL", "").strip(),
        )
