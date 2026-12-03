import re
from dataclasses import dataclass
from datetime import date, datetime

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import Booking
from app.llm import generate_json
from app.memory import clear_draft, get_draft, save_draft

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
FIELDS = ["name", "email", "date", "time"]
QUESTIONS = {
    "name": "What is your full name?",
    "email": "What email address should I put on the booking?",
    "date": "Which date would you like? For example 2026-12-10 or next Monday.",
    "time": "What time works for you? For example 14:30.",
}


class Extracted(BaseModel):
    wants_booking: bool
    cancel: bool
    name: str | None
    email: str | None
    date: str | None
    time: str | None


@dataclass
class Result:
    reply: str
    booking_id: str | None = None
    side_question: bool = False


def extract(message: str, booking_active: bool, today: date) -> Extracted | None:
    prompt = f"""Today is {today.isoformat()}.
You read one message from a user chatting with an assistant that answers
questions about documents and can book interviews.
A booking is already in progress: {booking_active}.
Fill the fields from this message only. Never guess a value that was not given.
- wants_booking: true if the user wants to book, schedule or arrange an interview
- cancel: true if the user wants to stop or cancel the booking
- name and email: exactly as written
- date: format YYYY-MM-DD, resolve words like tomorrow or next Friday using today
- time: 24 hour format HH:MM
Use null for anything not given.

Message: {message}"""
    return generate_json(prompt, Extracted)


def apply(draft: dict, ex: Extracted, today: date) -> list[str]:
    errors = []
    if ex.name and ex.name.strip():
        draft["name"] = ex.name.strip()
    if ex.email:
        email = ex.email.strip().lower()
        if EMAIL_RE.match(email):
            draft["email"] = email
        else:
            errors.append("That email does not look valid.")
    if ex.date:
        try:
            day = date.fromisoformat(ex.date)
        except ValueError:
            errors.append("I could not read that date.")
        else:
            if day < today:
                errors.append("That date is in the past.")
            else:
                draft["date"] = day.isoformat()
    if ex.time:
        try:
            slot = datetime.strptime(ex.time, "%H:%M").time()
        except ValueError:
            errors.append("I could not read that time.")
        else:
            draft["time"] = slot.strftime("%H:%M")
    return errors


def _next_question(draft: dict) -> str:
    missing = [f for f in FIELDS if f not in draft]
    return QUESTIONS[missing[0]] if missing else ""


def process(session_id: str, message: str, db: Session) -> Result | None:
    draft = get_draft(session_id)
    today = date.today()
    ex = extract(message, draft is not None, today)

    if ex is None:
        if draft is None:
            return None
        return Result(_next_question(draft), side_question=True)

    if draft is None:
        if not ex.wants_booking:
            return None
        draft = {}
    elif ex.cancel:
        clear_draft(session_id)
        return Result("Okay, I cancelled the booking.")

    before = dict(draft)
    errors = apply(draft, ex, today)
    if draft == before and not errors and not ex.wants_booking:
        return Result(_next_question(draft), side_question=True)

    missing = [f for f in FIELDS if f not in draft]
    if missing:
        save_draft(session_id, draft)
        intro = "Sure, I can book that. " if not before and not errors else ""
        return Result(" ".join(errors) + " " + intro + QUESTIONS[missing[0]])

    day = date.fromisoformat(draft["date"])
    slot = datetime.strptime(draft["time"], "%H:%M").time()
    taken = db.scalar(
        select(Booking).where(
            Booking.interview_date == day, Booking.interview_time == slot
        )
    )
    if taken:
        del draft["time"]
        save_draft(session_id, draft)
        return Result("That slot is already booked. Please choose another time or date.")

    booking = Booking(
        session_id=session_id,
        name=draft["name"],
        email=draft["email"],
        interview_date=day,
        interview_time=slot,
    )
    db.add(booking)
    db.commit()
    clear_draft(session_id)
    return Result(
        f"Done. {booking.name}, your interview is booked for "
        f"{day:%A, %d %B %Y} at {slot:%H:%M}, under {booking.email}.",
        booking_id=booking.id,
    )