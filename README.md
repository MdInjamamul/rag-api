# rag-api

Backend for the Palm Mind AI/ML intern task. Two APIs built with FastAPI:
document ingestion, and a conversational RAG chat that can also book interviews.

## Stack

- FastAPI and Pydantic
- Qdrant for vectors
- Postgres for document metadata and bookings
- Redis for chat memory and in-progress bookings
- Gemini for embeddings (gemini-embedding-001, 768 dimensions) and chat

## Run it

Needs Docker and Python 3.11 or newer.

```bash
git clone https://github.com
cd rag-api
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # then put your GEMINI_API_KEY in .env
docker compose up -d
uvicorn app.main:app --reload
```

Swagger UI is at http://localhost:8000/docs. Model names are set in `.env`.

## Endpoints

**POST /ingest** (multipart form)

- `file`: a .pdf or .txt
- `strategy`: `fixed` or `paragraph`

```bash
curl -F "file=@notes.pdf" -F "strategy=paragraph" http://localhost:8000/ingest
```

**POST /chat** (json)

```bash
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" \
  -d '{"session_id": "demo", "message": "What does the document say about X?"}'
```

Returns `answer`, `sources` (file, chunk, score) and `booking_id` when a booking was saved.

## How it works

- **Chunking:** `fixed` cuts 800 character pieces with 100 characters of overlap.
  `paragraph` keeps paragraphs together up to 800 characters and falls back to
  sentences for long ones.
- **Retrieval:** the question is embedded, the 4 closest chunks come from Qdrant,
  and they go into the prompt. Follow up questions are first rewritten into
  standalone ones using the chat history. No chain classes are used.
- **Memory:** the last 10 messages per session live in Redis with a 24 hour expiry.
- **Booking:** the LLM only reads name, email, date and time out of the message.
  Plain Python validates them, keeps the draft in Redis, asks for what is missing,
  and saves to Postgres. A unique constraint on date and time stops double booking.

## Tests and types

```bash
python -m pytest
python -m mypy app
```

## Known limits

- No auth, no rate limiting on the API itself
- Bookings are saved without a final confirmation step and no email is sent
- Dates use the server's timezone
- Re-uploading a file creates a second copy of its vectors
- Uploading a file with the same name replaces the earlier copy
