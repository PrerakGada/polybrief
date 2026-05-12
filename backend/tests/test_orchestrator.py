import pytest
from app.db import init_db, session_scope
from app.core import job_store
from app.core.file_store import save_upload
from app.models_db import Job
from app.pipeline.orchestrator import run_pipeline


pytestmark = pytest.mark.skipif(
    not __import__("os").environ.get("RUN_MODEL_TESTS"),
    reason="opt-in via RUN_MODEL_TESTS=1 — full pipeline loads models",
)


CAT_A = ("cat_a.txt", b"Cats are domestic mammals that purr and hunt mice. " * 30)
CAT_B = ("cat_b.txt", b"House cats sleep most of the day and groom themselves. " * 30)
PHYSICS = ("phys.txt", b"Quantum entanglement links particles across space. " * 30)


def _seed_job(files):
    init_db()
    job_id = job_store.create_job(n_docs=len(files))
    doc_ids = []
    for fn, content in files:
        doc_id = job_store.add_document(job_id, fn, "text/plain")
        save_upload(job_id, doc_id, fn, content)
        doc_ids.append(doc_id)
    return job_id, doc_ids


def test_two_cluster_pipeline():
    job_id, _ = _seed_job([CAT_A, CAT_B, PHYSICS])
    run_pipeline(job_id)
    with session_scope() as s:
        j = s.get(Job, job_id)
        assert j.status == "ready"
        assert j.n_clusters == 2
