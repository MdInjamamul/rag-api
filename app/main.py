# from fastapi import FastAPI

# app = FastAPI(title="RAG API")


# @app.get("/health")
# def health() -> dict:
#     return {"status": "ok"} // Testing the health endpoint

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import init_db
from app.routers import chat, ingest
from app.vectorstore import ensure_collection


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    ensure_collection()
    yield


app = FastAPI(title="RAG API", lifespan=lifespan)
app.include_router(ingest.router)
app.include_router(chat.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
