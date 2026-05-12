from pathlib import Path
from app.config import get_settings


def uploads_dir(job_id: str) -> Path:
    p = get_settings().data_dir / "uploads" / job_id
    p.mkdir(parents=True, exist_ok=True)
    return p


def faiss_dir(job_id: str) -> Path:
    p = get_settings().data_dir / "faiss" / job_id
    p.mkdir(parents=True, exist_ok=True)
    return p


def eval_dir(run_id: str) -> Path:
    p = get_settings().data_dir / "eval_runs" / run_id
    p.mkdir(parents=True, exist_ok=True)
    return p


def save_upload(job_id: str, doc_id: str, filename: str, data: bytes) -> Path:
    ext = Path(filename).suffix.lower() or ".bin"
    dest = uploads_dir(job_id) / f"{doc_id}{ext}"
    dest.write_bytes(data)
    return dest
