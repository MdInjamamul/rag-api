from app.llm import generate
from app.retrieval import retrieve

SYSTEM = (
    "You answer questions using only the context provided. "
    "If the context does not contain the answer, say you could not find it "
    "in the documents. Keep answers short and clear."
)


def condense_question(question: str, history: list[dict]) -> str:
    if not history:
        return question
    transcript = "\n".join(f"{m['role']}: {m['text']}" for m in history)
    prompt = (
        "Rewrite the last question so it makes sense on its own, using the "
        "conversation for context. Return only the rewritten question.\n\n"
        f"Conversation:\n{transcript}\n\nLast question: {question}"
    )
    return generate(prompt).strip() or question


def build_prompt(question: str, chunks: list[dict]) -> str:
    context = "\n\n".join(
        f"[{i + 1}] ({c['filename']})\n{c['text']}" for i, c in enumerate(chunks)
    )
    return f"Context:\n{context}\n\nQuestion: {question}"


def answer(question: str, history: list[dict]) -> tuple[str, list[dict]]:
    standalone = condense_question(question, history)
    chunks = retrieve(standalone)
    reply = generate(build_prompt(question, chunks), history=history, system=SYSTEM)
    return reply, chunks