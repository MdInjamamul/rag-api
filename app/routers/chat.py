from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.booking import process
from app.db import get_session
from app.memory import add_messages, get_history
from app.rag import answer

router = APIRouter()


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


class Source(BaseModel):
    filename: str
    chunk_index: int
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    booking_id: str | None = None


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, db: Session = Depends(get_session)) -> ChatResponse:
    history = get_history(req.session_id)
    booking = process(req.session_id, req.message, db)

    booking_id = None
    chunks: list[dict] = []
    if booking and not booking.side_question:
        reply, booking_id = booking.reply, booking.booking_id
    else:
        reply, chunks = answer(req.message, history)
        if booking:
            reply = f"{reply}\n\nBack to your booking: {booking.reply}"

    add_messages(
        req.session_id,
        {"role": "user", "text": req.message},
        {"role": "model", "text": reply},
    )
    return ChatResponse(
        answer=reply,
        sources=[
            Source(filename=c["filename"], chunk_index=c["chunk_index"], score=c["score"])
            for c in chunks
        ],
        booking_id=booking_id,
    )