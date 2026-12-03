import pytest

from app.extractors import extract_text


def test_txt_is_trimmed() -> None:
    assert extract_text("a.txt", b"  hello  ") == "hello"


def test_unsupported_type() -> None:
    with pytest.raises(ValueError):
        extract_text("a.docx", b"x")