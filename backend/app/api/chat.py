from datetime import datetime
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.file_store import faiss_dir
from app.db import session_scope
from app.models_api import ChatAnswer
from app.models_db import ChatMessage, Job
from app.pipeline.rag.generator import generate_answer, list_generators
from app.pipeline.rag.index import FaissIndex

router = APIRouter()


class ChatRequest(BaseModel):
    question: str
    generator: str = "flan-t5"


@router.get("/generators")
def get_generators() -> list[dict]:
    return list_generators()


@router.post("/jobs/{job_id}/chat")
def chat(job_id: str, req: ChatRequest) -> ChatAnswer:
    with session_scope() as s:
        j = s.get(Job, job_id)
        if not j:
            raise HTTPException(404, "job not found")
    fdir = faiss_dir(job_id)
    if not (fdir / "index.bin").exists():
        raise HTTPException(409, "index not ready yet")
    idx = FaissIndex.load(fdir)
    hits = idx.search(req.question, k=5)
    answer = generate_answer(req.question, hits, generator=req.generator)
    with session_scope() as s:
        s.add(ChatMessage(job_id=job_id, role="user", content=req.question))
        s.add(ChatMessage(
            job_id=job_id, role="assistant", content=answer.answer,
            citations_json=[c.model_dump() for c in answer.citations],
            generator=answer.generator,
        ))
    return answer


@router.get("/jobs/{job_id}/messages")
def list_messages(job_id: str) -> list[dict]:
    with session_scope() as s:
        rows = s.query(ChatMessage).filter_by(job_id=job_id).order_by(ChatMessage.id.asc()).all()
        return [
            {
                "id": m.id, "role": m.role, "content": m.content,
                "citations": m.citations_json or [],
                "generator": m.generator, "created_at": m.created_at.isoformat(),
            } for m in rows
        ]
