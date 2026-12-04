# Progress

Task: two FastAPI endpoints, document ingestion and conversational RAG with interview booking.
Stack: FastAPI, Qdrant, Postgres, Redis, Gemini (embedding 768 dim).

## Done

- Phase 0: skeleton, docker compose, config, setup check

## Next

- Phase 1: text extraction (PDF/TXT) and two chunkers

## Decisions

- Vector DB is Qdrant. Metadata and bookings go in Postgres. Chat memory in Redis.
- Model names live in .env, never hardcoded.

---

## Done

- Phase 0: skeleton, docker compose, config, setup check
- Phase 1: text extraction (pdf, txt) and two chunkers with tests

## Next

- Phase 2: embeddings, Qdrant collection (size 768), Postgres metadata tables, /ingest endpoint

## Decisions

- Chat model is gemini-3.5-flash-lite (2.5 flash is closed to new users)
- Chunk strategies: "fixed" (800 chars, 100 overlap) and "paragraph" (max 800 chars)
- A stale CHAT_MODEL env var in the terminal overrides .env, so check env vars when config looks ignored
- Re-ingesting a filename deletes its old vectors and document row first.

---

## Done

- Phase 0: skeleton, docker compose, config, setup check
- Phase 1: text extraction (pdf, txt) and two chunkers with tests
- Phase 2: /ingest endpoint, embeddings (batched, retry on 429), Qdrant storage, Postgres documents table

## Next

- Phase 3: retrieval, prompt building, Redis memory, /chat endpoint

## Decisions (add)

- Embeddings use task_type RETRIEVAL_DOCUMENT for chunks and RETRIEVAL_QUERY for questions
- Qdrant collection "documents", cosine distance, size from EMBED_DIM
- Each chunk is a Qdrant point with payload: document_id, filename, chunk_index, text
- Order in /ingest: embed, then Qdrant, then Postgres commit

---

## Done

- Phase 3: /chat endpoint, hand written RAG (retrieve, prompt, generate), Redis memory

## Next

- Phase 4: interview booking flow inside /chat, bookings table in Postgres

## Decisions (add)

- Memory: Redis list per session, last 10 messages, 24h expiry
- Follow up questions are rewritten into standalone questions before retrieval
- Top 4 chunks go into the prompt; system prompt forbids answers outside the context
- One shared Gemini client in app/gemini.py

---

## Done

- Phase 4: booking flow inside /chat (LLM extracts fields, Python validates), bookings table, tests

## Next

- Phase 5: README, cleanup, error handling pass, final tests, submit

## Decisions (add)

- Booking draft lives in Redis (1 hour expiry), final booking in Postgres
- LLM only extracts fields as JSON; validation and the save decision are plain Python
- Unique constraint on date+time, so no double booking
- Questions asked mid-booking are answered, then the booking question is repeated
