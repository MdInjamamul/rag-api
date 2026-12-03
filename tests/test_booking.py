from datetime import date

from app.booking import Extracted, apply

TODAY = date(2026, 12, 4)


def ex(**kw) -> Extracted:
    base = dict(
        wants_booking=False, cancel=False, name=None, email=None, date=None, time=None
    )
    return Extracted(**{**base, **kw})


def test_valid_fields_are_saved():
    draft = {}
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


def test_bad_email_is_rejected():
    draft = {}
    assert apply(draft, ex(email="not-an-email"), TODAY)
    assert "email" not in draft


def test_past_date_is_rejected():
    draft = {}
    assert apply(draft, ex(date="2026-12-01"), TODAY)
    assert "date" not in draft


def test_bad_time_is_rejected():
    draft = {}
    assert apply(draft, ex(time="25:99"), TODAY)
    assert "time" not in draft