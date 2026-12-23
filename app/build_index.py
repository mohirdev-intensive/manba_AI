"""Embed the sample documents once and save the result: python -m app.build_index"""
import time

import numpy as np

from app.chunking import load_folder
from app.config import DOCUMENTS, INDEX
from app.llm import Gemini
from app.search import save_vectors

# The free tier allows 100 texts per minute, and every text in a batch counts.
BATCH = 90
PAUSE_SECONDS = 61


def main() -> None:
    passages = load_folder(DOCUMENTS)
    items = [(p.document_title, f"{p.section}. {p.text}") for p in passages]
    gemini = Gemini.from_env()
    vectors = []
    for start in range(0, len(items), BATCH):
        if start:
            print(f"{start}/{len(items)} done, waiting for the per-minute limit")
            time.sleep(PAUSE_SECONDS)
        vectors.append(gemini.embed_documents(items[start : start + BATCH]))
    save_vectors(INDEX, passages, np.concatenate(vectors))
    print(f"{len(passages)} passages -> {INDEX}")


if __name__ == "__main__":
    main()
