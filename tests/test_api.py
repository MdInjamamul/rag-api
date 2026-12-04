from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_rejects_unsupported_file() -> None:
    res = client.post("/ingest", files={"file": ("a.docx", b"x")})
    assert res.status_code == 400


def test_rejects_unknown_strategy() -> None:
    res = client.post(
        "/ingest", files={"file": ("a.txt", b"hello")}, data={"strategy": "nope"}
    )
    assert res.status_code == 400


def test_empty_file() -> None:
    res = client.post("/ingest", files={"file": ("a.txt", b"   ")})
    assert res.status_code == 422