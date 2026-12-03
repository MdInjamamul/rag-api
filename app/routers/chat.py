from fastapi import APIRouter
from pydantic import BaseModel, Field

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


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    history = get_history(req.session_id)
    reply, chunks = answer(req.message, history)
    add_messages(
        req.session_id,
        {"role": "user", "text": req.message},
        {"role": "model", "text": reply},
    )
    return ChatResponse(
        answer=reply,
        sources=[
            Source(
                filename=c["filename"],
                chunk_index=c["chunk_index"],
                score=c["score"],
            )
            for c in chunks
        ],
    )