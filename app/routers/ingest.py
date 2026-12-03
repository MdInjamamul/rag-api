import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.chunkers import chunk_text
from app.db import Document, get_session
from app.embeddings import embed_documents
from app.extractors import extract_text
from app.vectorstore import upsert_chunks

router = APIRouter()


@router.post("/ingest")
def ingest(
    file: UploadFile = File(...),
    strategy: str = Form("fixed"),
    session: Session = Depends(get_session),
) -> dict:
    filename = file.filename or "unnamed"
    try:
        text = extract_text(filename, file.file.read())
        chunks = chunk_text(text, strategy)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not chunks:
        raise HTTPException(status_code=422, detail="no text found in the file")

    document_id = str(uuid.uuid4())
    vectors = embed_documents(chunks)
    upsert_chunks(document_id, filename, chunks, vectors)

    session.add(
        Document(id=document_id, filename=filename, strategy=strategy, chunk_count=len(chunks))
    )
    session.commit()
    return {"document_id": document_id, "filename": filename, "chunks": len(chunks)}