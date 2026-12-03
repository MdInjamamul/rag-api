from google.genai import types

from app.config import settings
from app.gemini import client


def generate(
    prompt: str, history: list[dict] | None = None, system: str | None = None
) -> str:
    contents = [
        types.Content(role=m["role"], parts=[types.Part(text=m["text"])])
        for m in history or []
    ]
    contents.append(types.Content(role="user", parts=[types.Part(text=prompt)]))
    res = client.models.generate_content(
        model=settings.chat_model,
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=system, temperature=0.2),
    )
    return res.text or ""