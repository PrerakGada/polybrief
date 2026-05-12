from app.db import init_db
from app.core import job_store


def test_create_job_and_set_stage():
    init_db()
    job_id = job_store.create_job(n_docs=3)
    assert len(job_id) == 12
    job_store.set_stage(job_id, "parsing", "running")
    job_store.set_stage(job_id, "parsing", "done", detail="3/3 parsed")
    job_store.set_job_status(job_id, "ready")
