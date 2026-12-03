import time

from google import genai
from google.genai import errors

from app.config import settings

client = genai.Client(api_key=settings.gemini_api_key)
BATCH_SIZE = 50


def _embed_batch(texts: list[str], task_type: str, retries: int = 5) -> list[list[float]]:
    for attempt in range(retries):
        try:
            res = client.models.embed_content(
                model=settings.embed_model,
                contents=texts,
                config={
                    "output_dimensionality": settings.embed_dim,
                    "task_type": task_type,
                },
            )
            return [e.values for e in res.embeddings]
        except errors.ClientError as exc:
            if exc.code != 429 or attempt == retries - 1:
                raise
            time.sleep(2 * 2**attempt)
    return []


def embed_documents(texts: list[str]) -> list[list[float]]:
    vectors: list[list[float]] = []
    for i in range(0, len(texts), BATCH_SIZE):
        vectors.extend(_embed_batch(texts[i:i + BATCH_SIZE], "RETRIEVAL_DOCUMENT"))
    return vectors


def embed_query(text: str) -> list[float]:
    return _embed_batch([text], "RETRIEVAL_QUERY")[0]