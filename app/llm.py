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
INPUT_PRICE, OUTPUT_PRICE, EMBEDDING_PRICE = 0.30, 2.50, 0.20
CHARACTERS_PER_TOKEN = 2  # a careful guess for Uzbek and Russian: real texts have more
TEMPORARY_ERRORS = {500, 502, 503, 504}
MAX_OUTPUT_TOKENS = 2000  # stops a rambling answer from becoming an expensive one
TIMEOUT_SECONDS = 20
ATTEMPTS = 3  # only for quick failures; a timeout is not repeated, it would hold a thread too long
# Most expensive question possible: about 10,000 tokens in, the longest answer out.
WORST_CASE_USD = (10_000 * INPUT_PRICE + MAX_OUTPUT_TOKENS * OUTPUT_PRICE) / 1e6


def embedding_cost(texts: list[str]) -> float:
    return sum(map(len, texts)) / CHARACTERS_PER_TOKEN * EMBEDDING_PRICE / 1e6


class LLMError(Exception):
    """The provider could not answer. The message is safe to log: it never contains the key."""

    def __init__(self, message: str, cost: float = 0.0):
        super().__init__(message)
        self.cost = cost  # dollars that may have been billed anyway


@dataclass(frozen=True)
class Usage:
    input_tokens: int
    output_tokens: int
    failed_cost: float = 0.0  # dollars a failed call may have been billed

    @property
    def cost(self) -> float:
        tokens = self.input_tokens * INPUT_PRICE + self.output_tokens * OUTPUT_PRICE
        return tokens / 1e6 + self.failed_cost

    def __add__(self, other: "Usage") -> "Usage":
        return Usage(
            self.input_tokens + other.input_tokens,
            self.output_tokens + other.output_tokens,
            self.failed_cost + other.failed_cost,
        )


class Gemini:
    def __init__(self, api_key: str, transport: httpx.BaseTransport | None = None):
        self._http = httpx.Client(
            headers={"x-goog-api-key": api_key}, timeout=TIMEOUT_SECONDS, transport=transport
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
                    "maxOutputTokens": MAX_OUTPUT_TOKENS,
                },
            },
        )
        # Read the usage first: an unusable answer is billed too.
        used = data.get("usageMetadata", {})
        output = used.get("candidatesTokenCount", 0) + used.get("thoughtsTokenCount", 0)
        usage = Usage(used.get("promptTokenCount", 0), output)
        try:
            parts = data["candidates"][0]["content"]["parts"]
            result = json.loads("".join(part.get("text", "") for part in parts))
        except (KeyError, IndexError, TypeError, ValueError) as error:
            raise LLMError("the model returned no usable answer", usage.cost) from error
        if not isinstance(result, dict):
            raise LLMError("the model returned no usable answer", usage.cost)
        return result, usage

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
        try:
            vectors = [item["values"] for item in data["embeddings"]]
        except (KeyError, TypeError) as error:
            raise LLMError("the provider returned no embeddings") from error
        if len(vectors) != len(texts):
            raise LLMError("the provider returned a different number of embeddings")
        matrix = np.array(vectors, dtype=np.float32)
        return matrix / np.linalg.norm(matrix, axis=1, keepdims=True)

    def _post(self, path: str, body: dict) -> dict:
        for attempt in range(1, ATTEMPTS + 1):
            try:
                response = self._http.post(f"{API}/{path}", json=body)
            except httpx.HTTPError as error:
                reason = type(error).__name__
                if isinstance(error, httpx.TimeoutException):
                    # It may have finished, and billed, without us.
                    raise LLMError(f"request to {path} timed out", WORST_CASE_USD) from error
            else:
                if response.status_code == 200:
                    try:
                        data = response.json()
                    except ValueError:
                        data = None
                    if isinstance(data, dict):
                        return data
                    raise LLMError(f"{path} returned something other than JSON", WORST_CASE_USD)
                reason = f"HTTP {response.status_code}"
                if response.status_code not in TEMPORARY_ERRORS:
                    break
            if attempt < ATTEMPTS:
                time.sleep(attempt)
        raise LLMError(f"request to {path} failed: {reason}")
