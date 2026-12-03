from typing import Any

from app.embeddings import embed_query
from app.vectorstore import COLLECTION, qdrant


def retrieve(query: str, top_k: int = 4) -> list[dict[str, Any]]:
    vector = embed_query(query)
    hits = qdrant.query_points(COLLECTION, query=vector, limit=top_k).points
    chunks: list[dict[str, Any]] = []
    for hit in hits:
        payload = hit.payload or {}
        chunks.append(
            {
                "text": payload.get("text", ""),
                "filename": payload.get("filename", ""),
                "chunk_index": payload.get("chunk_index", 0),
                "score": hit.score,
            }
        )
    return chunks