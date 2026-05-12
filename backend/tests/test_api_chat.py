import pytest
from fastapi.testclient import TestClient
from app.main import app


def test_chat_endpoint_404_for_missing_job():
    client = TestClient(app)
    r = client.post("/api/jobs/nope/chat", json={"question": "hi", "generator": "flan-t5"})
    assert r.status_code == 404


def test_generators_listed():
    client = TestClient(app)
    r = client.get("/api/generators")
    assert r.status_code == 200
    ids = {g["id"] for g in r.json()}
    assert "flan-t5" in ids
