from typing import TypeVar

from google.genai import types
from pydantic import BaseModel

from app.config import settings
from app.gemini import client

T = TypeVar("T", bound=BaseModel)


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


def generate_json(prompt: str, schema: type[T]) -> T | None:
    res = client.models.generate_content(
        model=settings.chat_model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0,
        ),
    )
    parsed = res.parsed
    return parsed if isinstance(parsed, schema) else None
