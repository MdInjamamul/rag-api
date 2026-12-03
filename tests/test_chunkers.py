import pytest

from app.chunkers import by_paragraph, chunk_text, fixed_size


def test_fixed_size_overlap():
    chunks = fixed_size("a" * 250, size=100, overlap=20)
    assert [len(c) for c in chunks] == [100, 100, 90]


def test_paragraphs_stay_whole():
    text = "first para.\n\nsecond para."
    assert by_paragraph(text, max_chars=15) == ["first para.", "second para."]


def test_long_paragraph_splits_on_sentences():
    text = "One two three. Four five six. Seven eight nine."
    chunks = by_paragraph(text, max_chars=30)
    assert len(chunks) > 1
    assert all(len(c) <= 30 for c in chunks)


def test_unknown_strategy():
    with pytest.raises(ValueError):
        chunk_text("x", "nope")