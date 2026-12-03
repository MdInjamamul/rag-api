from app.embeddings import embed_query
from app.vectorstore import COLLECTION, qdrant


def retrieve(query: str, top_k: int = 4) -> list[dict]:
    vector = embed_query(query)
    hits = qdrant.query_points(COLLECTION, query=vector, limit=top_k).points
    return [
        {
            "text": h.payload["text"],
            "filename": h.payload["filename"],
            "chunk_index": h.payload["chunk_index"],
            "score": h.score,
        }
        for h in hits
    ]