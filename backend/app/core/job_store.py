import uuid
from datetime import datetime
from app.db import session_scope
from app.models_db import Job, Document, Stage

STAGES = ["parsing", "relevance", "clustering", "summarizing", "indexing"]


def new_id() -> str:
    return uuid.uuid4().hex[:12]


def create_job(n_docs: int) -> str:
    job_id = new_id()
    with session_scope() as s:
        job = Job(id=job_id, status="pending", n_docs=n_docs)
        s.add(job)
        for st in STAGES:
            s.add(Stage(job_id=job_id, stage=st, status="pending"))
    return job_id


def add_document(job_id: str, filename: str, mime: str) -> str:
    doc_id = new_id()
    with session_scope() as s:
        s.add(Document(id=doc_id, job_id=job_id, filename=filename, mime=mime))
    return doc_id


def set_stage(job_id: str, stage: str, status: str, detail: str | None = None) -> None:
    with session_scope() as s:
        st = s.query(Stage).filter_by(job_id=job_id, stage=stage).first()
        if not st:
            return
        st.status = status
        st.detail = detail
        if status == "running":
            st.started_at = datetime.utcnow()
        if status in {"done", "failed"}:
            st.finished_at = datetime.utcnow()


def set_job_status(job_id: str, status: str, error: str | None = None) -> None:
    with session_scope() as s:
        j = s.get(Job, job_id)
        if not j:
            return
        j.status = status
        j.updated_at = datetime.utcnow()
        if error is not None:
            j.error = error
