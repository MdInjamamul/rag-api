import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.chunkers import chunk_text
from app.db import Document, get_session
from app.embeddings import embed_documents
from app.extractors import extract_text
from app.vectorstore import delete_by_filename, upsert_chunks

router = APIRouter()

MAX_UPLOAD_BYTES = 10 * 1024 * 1024


@router.post("/ingest")
def ingest(
    file: UploadFile = File(...),
    strategy: str = Form("fixed"),
    session: Session = Depends(get_session),
) -> dict[str, str | int]:
    filename = file.filename or "unnamed"
    data = file.file.read()
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="file is larger than 10 MB")
    try:
        text = extract_text(filename, data)
        chunks = chunk_text(text, strategy)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not chunks:
        raise HTTPException(status_code=422, detail="no text found in the file")

    document_id = str(uuid.uuid4())
    vectors = embed_documents(chunks)
    delete_by_filename(filename)
    upsert_chunks(document_id, filename, chunks, vectors)

    session.execute(delete(Document).where(Document.filename == filename))
    session.add(
        Document(id=document_id, filename=filename, strategy=strategy, chunk_count=len(chunks))
    )
    session.commit()
    return {"document_id": document_id, "filename": filename, "chunks": len(chunks)}