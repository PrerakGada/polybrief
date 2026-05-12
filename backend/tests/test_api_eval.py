from fastapi.testclient import TestClient
from app.main import app


def test_list_datasets():
    client = TestClient(app)
    r = client.get("/api/eval/datasets/list")
    assert r.status_code == 200
    names = r.json()
    assert "mini_news" in names


def test_unknown_dataset_returns_404():
    client = TestClient(app)
    r = client.post("/api/eval/run", json={"dataset_name": "no_such"})
    assert r.status_code == 404
