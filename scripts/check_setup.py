import redis
from google import genai
from qdrant_client import QdrantClient
from sqlalchemy import create_engine, text

from app.config import settings

QdrantClient(url=settings.qdrant_url).get_collections()
print("qdrant ok")

redis.from_url(settings.redis_url).ping()
print("redis ok")

with create_engine(settings.database_url).connect() as conn:
    conn.execute(text("select 1"))
print("postgres ok")

client = genai.Client(api_key=settings.gemini_api_key)
res = client.models.embed_content(
    model=settings.embed_model,
    contents="hello",
    config={"output_dimensionality": settings.embed_dim},
)
print("embedding length:", len(res.embeddings[0].values))
reply = client.models.generate_content(model=settings.chat_model, contents="Say hi")
print("chat ok:", reply.text)