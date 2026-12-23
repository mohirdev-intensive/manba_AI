"""All calls to the AI provider. To switch provider, write another class with the same methods."""
import json
import time
from dataclasses import dataclass

import httpx
import numpy as np

from app.config import Settings

API = "https://generativelanguage.googleapis.com/v1beta/models"
ANSWER_MODEL = "gemini-3.5-flash-lite"
EMBEDDING_MODEL = "gemini-embedding-2"
DIMENSIONS = 768
# Paid price in dollars per 1M tokens, checked 2026-12-24 (docs/RESEARCH.md). The free tier costs 0.
INPUT_PRICE, OUTPUT_PRICE = 0.30, 2.50
TEMPORARY_ERRORS = {500, 502, 503, 504}


class LLMError(Exception):
    """The provider could not answer. The message is safe to log: it never contains the key."""


@dataclass(frozen=True)
class Usage:
    input_tokens: int
    output_tokens: int

    @property
    def cost(self) -> float:
        return (self.input_tokens * INPUT_PRICE + self.output_tokens * OUTPUT_PRICE) / 1e6


class Gemini:
    def __init__(self, api_key: str, transport: httpx.BaseTransport | None = None):
        self._http = httpx.Client(
            headers={"x-goog-api-key": api_key}, timeout=60, transport=transport
        )

    @classmethod
    def from_env(cls) -> "Gemini":
        key = Settings.from_env().gemini_api_key
        if not key:
            raise LLMError("GEMINI_API_KEY is empty. Put the key in .env and save the file.")
        return cls(key)

    def embed_documents(self, items: list[tuple[str, str]]) -> np.ndarray:
        """items: (title, text). This model takes the task in the text, not as a parameter."""
        texts = [f"title: {title} | text: {text}" for title, text in items]
        return self._embed(texts)

    def embed_query(self, question: str) -> np.ndarray:
        return self._embed([f"task: search result | query: {question}"])[0]

    def generate_json(self, instructions: str, content: str, schema: dict) -> tuple[dict, Usage]:
        data = self._post(
            f"{ANSWER_MODEL}:generateContent",
            {
                "systemInstruction": {"parts": [{"text": instructions}]},
                "contents": [{"role": "user", "parts": [{"text": content}]}],
                "generationConfig": {
                    "responseMimeType": "application/json",
                    "responseSchema": schema,
                },
            },
        )
        try:
            parts = data["candidates"][0]["content"]["parts"]
            result = json.loads("".join(part.get("text", "") for part in parts))
        except (KeyError, IndexError, json.JSONDecodeError) as error:
            raise LLMError("the model returned no usable answer") from error
        used = data.get("usageMetadata", {})
        output = used.get("candidatesTokenCount", 0) + used.get("thoughtsTokenCount", 0)
        return result, Usage(used.get("promptTokenCount", 0), output)

    def _embed(self, texts: list[str]) -> np.ndarray:
        requests = [
            {
                "model": f"models/{EMBEDDING_MODEL}",
                "content": {"parts": [{"text": text}]},
                "outputDimensionality": DIMENSIONS,
            }
            for text in texts
        ]
        data = self._post(f"{EMBEDDING_MODEL}:batchEmbedContents", {"requests": requests})
        vectors = [item["values"] for item in data["embeddings"]]
        if len(vectors) != len(texts):
            raise LLMError("the provider returned a different number of embeddings")
        matrix = np.array(vectors, dtype=np.float32)
        return matrix / np.linalg.norm(matrix, axis=1, keepdims=True)

    def _post(self, path: str, body: dict, attempts: int = 3) -> dict:
        for attempt in range(1, attempts + 1):
            try:
                response = self._http.post(f"{API}/{path}", json=body)
            except httpx.HTTPError as error:
                reason = type(error).__name__
            else:
                if response.status_code == 200:
                    return response.json()
                reason = f"HTTP {response.status_code}"
                if response.status_code not in TEMPORARY_ERRORS:
                    break
            if attempt < attempts:
                time.sleep(attempt)
        raise LLMError(f"request to {path} failed: {reason}")
