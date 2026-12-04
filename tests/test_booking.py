from datetime import date
from typing import Any
from unittest.mock import MagicMock

import pytest

import app.booking as booking
from app.booking import Extracted, apply

TODAY = date(2026, 12, 4)


def ex(**kw: Any) -> Extracted:
    base: dict[str, Any] = dict(
        wants_booking=False,
        cancel=False,
        asks_question=False,
        name=None,
        email=None,
        date=None,
        time=None,
    )
    return Extracted(**{**base, **kw})


def test_valid_fields_are_saved() -> None:
    draft: dict[str, str] = {}
    errors = apply(
        draft,
        ex(name=" Sam ", email="Sam@Mail.com", date="2026-12-10", time="14:30"),
        TODAY,
    )
    assert errors == []
    assert draft == {
        "name": "Sam",
        "email": "sam@mail.com",
        "date": "2026-12-10",
        "time": "14:30",
    }


def test_bad_email_is_rejected() -> None:
    draft: dict[str, str] = {}
    assert apply(draft, ex(email="not-an-email"), TODAY)
    assert "email" not in draft


def test_past_date_is_rejected() -> None:
    draft: dict[str, str] = {}
    assert apply(draft, ex(date="2026-12-01"), TODAY)
    assert "date" not in draft


def test_bad_time_is_rejected() -> None:
    draft: dict[str, str] = {}
    assert apply(draft, ex(time="25:99"), TODAY)
    assert "time" not in draft


def test_unreadable_answer_gets_retry(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(booking, "get_draft", lambda sid: {"name": "Sam"})
    monkeypatch.setattr(booking, "save_draft", lambda sid, d: None)
    monkeypatch.setattr(booking, "extract", lambda m, a, t: ex())

    result = booking.process("s1", "abc", MagicMock())

    assert result is not None
    assert not result.side_question
    assert "email" in result.reply.lower()


def test_question_during_booking_is_side_question(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(booking, "get_draft", lambda sid: {"name": "Sam"})
    monkeypatch.setattr(booking, "extract", lambda m, a, t: ex(asks_question=True))

    result = booking.process("s1", "what does the doc say?", MagicMock())

    assert result is not None
    assert result.side_question