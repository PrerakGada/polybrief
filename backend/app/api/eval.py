import json
import uuid
from datetime import datetime
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel

from app.db import session_scope
from app.eval.rouge import score_dataset
from app.models_api import EvalResult
from app.models_db import EvalRun
from app.pipeline.summarize.extractive import textrank_sentences
from app.pipeline.summarize.abstractive import summarize_to_target

router = APIRouter()

DATASETS_DIR = Path(__file__).resolve().parent.parent / "eval" / "datasets"


class EvalRequest(BaseModel):
    dataset_name: str = "mini_news"


def _new_id() -> str:
    return uuid.uuid4().hex[:12]


def _run_eval(run_id: str, dataset_name: str) -> None:
    path = DATASETS_DIR / f"{dataset_name}.json"
    items = json.loads(path.read_text())
    scored = []
    for it in items:
        sents = textrank_sentences(it["source"], k=6)
        mid = " ".join(sents)
        candidate = summarize_to_target(mid, min_words=20, max_words=80)
        scored.append({
            "id": it["id"], "candidate": candidate, "reference": it["reference"],
        })
    agg = score_dataset(scored)
    with session_scope() as s:
        r = s.get(EvalRun, run_id)
        r.status = "done"
        r.finished_at = datetime.utcnow()
        r.results_json = {"items": scored, **agg}


@router.post("/eval/run")
def start_eval(req: EvalRequest, background: BackgroundTasks) -> dict:
    path = DATASETS_DIR / f"{req.dataset_name}.json"
    if not path.exists():
        raise HTTPException(404, f"unknown dataset: {req.dataset_name}")
    run_id = _new_id()
    with session_scope() as s:
        s.add(EvalRun(id=run_id, dataset_name=req.dataset_name, status="running"))
    background.add_task(_run_eval, run_id, req.dataset_name)
    return {"id": run_id}


@router.get("/eval/{run_id}")
def get_eval(run_id: str) -> EvalResult:
    with session_scope() as s:
        r = s.get(EvalRun, run_id)
        if not r:
            raise HTTPException(404, "eval run not found")
        results = r.results_json or {}
        return EvalResult(
            id=r.id, dataset_name=r.dataset_name, status=r.status,
            rouge1=results.get("rouge1_avg"),
            rouge2=results.get("rouge2_avg"),
            rougeL=results.get("rougeL_avg"),
            per_doc=results.get("per_doc"),
        )


@router.get("/eval/datasets/list")
def list_datasets() -> list[str]:
    return sorted(p.stem for p in DATASETS_DIR.glob("*.json"))
