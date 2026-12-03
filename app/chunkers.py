import re

from collections.abc import Callable

def fixed_size(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    chunks = []
    step = size - overlap
    for start in range(0, len(text), step):
        piece = text[start:start + size].strip()
        if piece:
            chunks.append(piece)
        if start + size >= len(text):
            break
    return chunks


def _pack(units: list[str], max_chars: int, sep: str) -> list[str]:
    chunks = []
    current = ""
    for unit in units:
        if len(unit) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(fixed_size(unit, max_chars, 0))
        elif current and len(current) + len(sep) + len(unit) > max_chars:
            chunks.append(current)
            current = unit
        else:
            current = f"{current}{sep}{unit}" if current else unit
    if current:
        chunks.append(current)
    return chunks


def by_paragraph(text: str, max_chars: int = 800) -> list[str]:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    units = []
    for para in paragraphs:
        if len(para) <= max_chars:
            units.append(para)
        else:
            units.extend(s for s in re.split(r"(?<=[.!?])\s+", para) if s)
    return _pack(units, max_chars, "\n")


CHUNKERS: dict[str, Callable[[str], list[str]]] = {
    "fixed": fixed_size,
    "paragraph": by_paragraph,
}


def chunk_text(text: str, strategy: str) -> list[str]:
    if strategy not in CHUNKERS:
        raise ValueError(f"unknown strategy '{strategy}', use one of {list(CHUNKERS)}")
    return CHUNKERS[strategy](text)