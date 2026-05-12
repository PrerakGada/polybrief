import io
import time
from fastapi.testclient import TestClient
from app.main import app


def _upload(client, files_bytes):
    fileparts = [("files", (fn, io.BytesIO(b), "text/plain")) for fn, b in files_bytes]
    r = client.post("/api/jobs", files=fileparts)
    assert r.status_code == 200, r.text
    return r.json()


def test_create_job_returns_id():
    client = TestClient(app)
    data = _upload(client, [("a.txt", b"Cats are mammals. " * 20)])
    assert "job_id" in data
    job_id = data["job_id"]
    r = client.get(f"/api/jobs/{job_id}")
    assert r.status_code == 200
    body = r.json()
    assert body["id"] == job_id
    assert body["status"] in {"pending", "running", "ready", "failed"}


def test_oversized_upload_rejected():
    client = TestClient(app)
    big = b"x" * (51 * 1024 * 1024)
    r = client.post("/api/jobs", files=[("files", ("big.txt", io.BytesIO(big), "text/plain"))])
    assert r.status_code == 413
