import shutil
from datetime import datetime
from fastapi import APIRouter, BackgroundTasks, File, HTTPException, UploadFile
from sqlalchemy.orm import joinedload

from app.config import get_settings
from app.core import job_store
from app.core.file_store import save_upload, uploads_dir, faiss_dir
from app.db import session_scope
from app.models_api import (
    DocStats, DocumentOut, JobOut, JobResult, RelevancePairOut, StageOut, SummaryOut,
)
from app.models_db import Cluster, Document, Job, RelevancePair, Stage
from app.pipeline.orchestrator import run_pipeline

router = APIRouter()

ALLOWED_EXT = {".pdf", ".docx", ".txt"}


def _job_to_out(job: Job) -> JobOut:
    stages = [StageOut(
        stage=s.stage, status=s.status, started_at=s.started_at,
        finished_at=s.finished_at, detail=s.detail
    ) for s in sorted(job.stages, key=lambda x: x.id)]
    docs = [DocumentOut(
        id=d.id, filename=d.filename, mime=d.mime, n_pages=d.n_pages,
        n_words=d.n_words, parse_status=d.parse_status, parse_error=d.parse_error,
    ) for d in job.documents]
    return JobOut(
        id=job.id, status=job.status, created_at=job.created_at, updated_at=job.updated_at,
        error=job.error, n_docs=job.n_docs, n_clusters=job.n_clusters,
        stages=stages, documents=docs,
    )


@router.post("/jobs")
async def create_job(background: BackgroundTasks, files: list[UploadFile] = File(...)) -> dict:
    settings = get_settings()
    if not files:
        raise HTTPException(400, "no files uploaded")

    max_file = settings.max_file_mb * 1024 * 1024
    max_job = settings.max_job_mb * 1024 * 1024

    contents: list[tuple[str, str, bytes]] = []
    total = 0
    for f in files:
        ext = "." + (f.filename or "").rsplit(".", 1)[-1].lower()
        if ext not in ALLOWED_EXT:
            raise HTTPException(415, f"unsupported file type: {f.filename}")
        data = await f.read()
        if len(data) > max_file:
            raise HTTPException(413, f"{f.filename} exceeds {settings.max_file_mb}MB cap")
        total += len(data)
        if total > max_job:
            raise HTTPException(413, f"total upload exceeds {settings.max_job_mb}MB cap")
        contents.append((f.filename or "unnamed", f.content_type or "application/octet-stream", data))

    job_id = job_store.create_job(n_docs=len(contents))
    for filename, mime, data in contents:
        doc_id = job_store.add_document(job_id, filename, mime)
        save_upload(job_id, doc_id, filename, data)

    background.add_task(run_pipeline, job_id)
    return {"job_id": job_id}


@router.get("/jobs")
def list_jobs() -> list[JobOut]:
    with session_scope() as s:
        rows = s.query(Job).options(joinedload(Job.stages), joinedload(Job.documents)).order_by(Job.created_at.desc()).all()
        return [_job_to_out(j) for j in rows]


@router.get("/jobs/{job_id}")
def get_job(job_id: str) -> JobOut:
    with session_scope() as s:
        j = s.query(Job).options(joinedload(Job.stages), joinedload(Job.documents)).filter_by(id=job_id).first()
        if not j:
            raise HTTPException(404, "job not found")
        return _job_to_out(j)


@router.get("/jobs/{job_id}/result")
def get_result(job_id: str) -> JobResult:
    with session_scope() as s:
        j = s.query(Job).options(
            joinedload(Job.stages), joinedload(Job.documents),
            joinedload(Job.pairs), joinedload(Job.clusters),
        ).filter_by(id=job_id).first()
        if not j:
            raise HTTPException(404, "job not found")

        job_out = _job_to_out(j)
        pairs = [RelevancePairOut(
            doc_a=p.doc_a, doc_b=p.doc_b,
            m1_score=p.m1_score, m2_score=p.m2_score, m3_score=p.m3_score,
            votes_same=p.votes_same, final_same=p.final_same,
            weighted_score=p.weighted_score,
        ) for p in j.pairs]
        summaries = [SummaryOut(
            cluster_id=c.id, label=c.label, members=c.members_json or [],
            extractive_sentences=c.extractive_sentences or [],
            abstractive_text=c.abstractive_text or "",
            word_count=c.word_count or 0,
        ) for c in j.clusters]

        doc_stats: list[DocStats] = []
        for d in j.documents:
            up = uploads_dir(job_id)
            try:
                size = next((p for p in up.iterdir() if p.stem == d.id)).stat().st_size
            except StopIteration:
                size = 0
            doc_stats.append(DocStats(
                doc_id=d.id, filename=d.filename, n_words=d.n_words,
                n_sentences=max(1, d.n_words // 18), top_keywords=[],
                language=None, file_size_bytes=size,
            ))
        return JobResult(job=job_out, pairs=pairs, summaries=summaries, doc_stats=doc_stats)


@router.delete("/jobs/{job_id}")
def delete_job(job_id: str) -> dict:
    with session_scope() as s:
        j = s.get(Job, job_id)
        if not j:
            raise HTTPException(404, "job not found")
        s.delete(j)
    shutil.rmtree(uploads_dir(job_id), ignore_errors=True)
    shutil.rmtree(faiss_dir(job_id), ignore_errors=True)
    return {"ok": True}
