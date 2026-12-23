from pathlib import Path

ROOT = Path(__file__).parent.parent
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
DOCUMENTS = ROOT / "documents" / "namuna-bank"
INDEX = ROOT / "index" / "namuna-bank.npz"
PROMPT = ROOT / "prompts" / "answer-v1.md"
