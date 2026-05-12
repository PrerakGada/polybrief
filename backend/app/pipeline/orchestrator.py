import time
from pathlib import Path
from app.core import job_store
from app.core.file_store import uploads_dir, faiss_dir
from app.db import session_scope
from app.models_db import Job, Document, Cluster, RelevancePair
from app.pipeline.parsing import parse_document, ParseError
from app.pipeline.relevance.ensemble import run_ensemble
from app.pipeline.clustering import cluster_from_votes
from app.pipeline.summarize.extractive import textrank_sentences
from app.pipeline.summarize.abstractive import summarize_to_target
from app.pipeline.rag.chunker import chunk_text
from app.pipeline.rag.index import FaissIndex


def _doc_paths(job_id: str) -> dict[str, Path]:
    base = uploads_dir(job_id)
    out: dict[str, Path] = {}
    for p in base.iterdir():
        if p.is_file():
            out[p.stem] = p
    return out


def run_pipeline(job_id: str) -> None:
    job_store.set_job_status(job_id, "running")
    try:
        _stage_parsing(job_id)
        texts, ids = _load_parsed(job_id)
        if not texts:
            raise RuntimeError("no documents parsed successfully")
        clusters = _stage_relevance_and_cluster(job_id, texts, ids) if len(ids) > 1 else [list(ids)]
        _stage_summarize(job_id, clusters, texts, ids)
        _stage_indexing(job_id, texts, ids)
        with session_scope() as s:
            j = s.get(Job, job_id)
            j.n_clusters = len(clusters)
        job_store.set_job_status(job_id, "ready")
    except Exception as e:
        job_store.set_job_status(job_id, "failed", error=str(e))
        raise


def _stage_parsing(job_id: str) -> None:
    job_store.set_stage(job_id, "parsing", "running")
    paths = _doc_paths(job_id)
    n_ok = 0
    with session_scope() as s:
        docs = s.query(Document).filter_by(job_id=job_id).all()
        for d in docs:
            p = paths.get(d.id)
            if not p:
                d.parse_status = "failed"
                d.parse_error = "file missing"
                continue
            try:
                res = parse_document(p)
                d.n_pages = res.n_pages
                d.n_words = res.n_words
                d.mime = res.mime
                d.parse_status = "ok"
                (p.with_suffix(".txt.cache")).write_text(res.text, encoding="utf-8")
                n_ok += 1
            except ParseError as e:
                d.parse_status = "failed"
                d.parse_error = str(e)
    if n_ok == 0:
        job_store.set_stage(job_id, "parsing", "failed", detail="0 documents parsed")
        raise RuntimeError("0/N documents parsed")
    job_store.set_stage(job_id, "parsing", "done", detail=f"{n_ok} documents parsed")


def _load_parsed(job_id: str) -> tuple[list[str], list[str]]:
    paths = _doc_paths(job_id)
    texts: list[str] = []
    ids: list[str] = []
    with session_scope() as s:
        for d in s.query(Document).filter_by(job_id=job_id, parse_status="ok").all():
            p = paths.get(d.id)
            if not p:
                continue
            cache = p.with_suffix(".txt.cache")
            if cache.exists():
                texts.append(cache.read_text(encoding="utf-8"))
                ids.append(d.id)
    return texts, ids


def _stage_relevance_and_cluster(job_id: str, texts: list[str], ids: list[str]) -> list[list[str]]:
    job_store.set_stage(job_id, "relevance", "running")
    res = run_ensemble(texts)
    with session_scope() as s:
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                s.add(RelevancePair(
                    job_id=job_id,
                    doc_a=ids[i],
                    doc_b=ids[j],
                    m1_score=float(res.m1[i, j]),
                    m2_score=float(res.m2[i, j]),
                    m3_score=float(res.m3[i, j]),
                    votes_same=int(res.votes[i, j]),
                    final_same=bool(res.final[i, j]),
                    weighted_score=float(res.weighted[i, j]),
                ))
    job_store.set_stage(job_id, "relevance", "done")
    job_store.set_stage(job_id, "clustering", "running")
    clusters = cluster_from_votes(res.final, ids)
    job_store.set_stage(job_id, "clustering", "done", detail=f"{len(clusters)} clusters")
    return clusters


def _stage_summarize(job_id: str, clusters: list[list[str]], texts: list[str], ids: list[str]) -> None:
    job_store.set_stage(job_id, "summarizing", "running")
    by_id = dict(zip(ids, texts))
    with session_scope() as s:
        for idx, members in enumerate(clusters, start=1):
            label = "Combined" if len(clusters) == 1 else f"Cluster {chr(ord('A') + idx - 1)}"
            combined_text = "\n\n".join(by_id[m] for m in members)
            sents = textrank_sentences(combined_text, k=10)
            mid = " ".join(sents)
            abstract = summarize_to_target(mid, min_words=100, max_words=150)
            s.add(Cluster(
                job_id=job_id,
                label=label,
                members_json=members,
                extractive_sentences=sents,
                abstractive_text=abstract,
                word_count=len(abstract.split()),
            ))
    job_store.set_stage(job_id, "summarizing", "done")


def _stage_indexing(job_id: str, texts: list[str], ids: list[str]) -> None:
    job_store.set_stage(job_id, "indexing", "running")
    chunks = []
    for doc_id, text in zip(ids, texts):
        chunks.extend(chunk_text(text, chunk_words=200, overlap_words=50, doc_id=doc_id))
    if not chunks:
        job_store.set_stage(job_id, "indexing", "failed", detail="no chunks")
        return
    idx = FaissIndex.build(chunks)
    idx.save(faiss_dir(job_id))
    job_store.set_stage(job_id, "indexing", "done", detail=f"{len(chunks)} chunks")
