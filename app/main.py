"""Web server. Run locally: uvicorn app.main:app --reload"""
from pathlib import Path

from fastapi import FastAPI

VERSION = (Path(__file__).parent.parent / "VERSION").read_text(encoding="utf-8").strip()

app = FastAPI(title="manba_AI", version=VERSION)


@app.get("/health")
def health() -> dict[str, str]:
    """Shows that the server is up and which version is deployed."""
    return {"status": "ok", "version": VERSION}
