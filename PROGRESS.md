# Progress

Task: two FastAPI endpoints, document ingestion and conversational RAG with interview booking.
StackUsed: FastAPI, Qdrant, Postgres, Redis, Gemini (embedding 768 dim).

## Done

- Phase 0: skeleton, docker compose, config, setup check
- Phase 1: text extraction (pdf, txt) and two chunkers with tests

## Next

- Phase 2: embeddings, Qdrant collection (size 768), Postgres metadata tables, /ingest endpoint

## Decisions

- Vector DB is Qdrant. Metadata and bookings go in Postgres. Chat memory in Redis.
- Model names live in .env, not hardcoded.
- Chat model is gemini-3.5-flash-lite (2.5 flash is closed to new users)
- Chunk strategies: "fixed" (800 chars, 100 overlap) and "paragraph" (max 800 chars)
- A stale CHAT_MODEL env var in the terminal overrides .env, so check env vars when config looks ignored
