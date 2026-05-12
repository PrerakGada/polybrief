from dataclasses import dataclass
from functools import lru_cache
import httpx
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

from app.config import get_settings
from app.models_api import ChatAnswer, ChatCitation
from app.pipeline.rag.index import Hit


FLAN_MODEL = "google/flan-t5-base"
OLLAMA_MODEL = "phi3:mini"


@dataclass
class _LoadedFlan:
    tok: object
    mdl: object
    device: str


def _device() -> str:
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


@lru_cache(maxsize=1)
def _flan() -> _LoadedFlan:
    tok = AutoTokenizer.from_pretrained(FLAN_MODEL)
    mdl = AutoModelForSeq2SeqLM.from_pretrained(FLAN_MODEL)
    dev = _device()
    mdl.to(dev)
    mdl.eval()
    return _LoadedFlan(tok=tok, mdl=mdl, device=dev)


def ollama_available() -> bool:
    base = get_settings().ollama_url.rstrip("/")
    try:
        r = httpx.get(f"{base}/api/tags", timeout=1.5)
        if r.status_code != 200:
            return False
        names = {m.get("name", "") for m in r.json().get("models", [])}
        return any(n.startswith(OLLAMA_MODEL.split(":")[0]) for n in names)
    except Exception:
        return False


def list_generators() -> list[dict]:
    return [
        {"id": "flan-t5", "label": "Flan-T5 base (local)", "available": True},
        {"id": "phi-3-ollama", "label": "Phi-3 mini (Ollama)", "available": ollama_available()},
    ]


def build_prompt(question: str, hits: list[Hit]) -> str:
    blocks = []
    for h in hits:
        tag = f"[doc_{h.chunk.doc_id}"
        if h.chunk.page is not None:
            tag += f", p.{h.chunk.page}"
        tag += "]"
        blocks.append(f"{tag} {h.chunk.text}")
    context = "\n".join(blocks)
    return (
        "Use only the context to answer. Cite sources inline as [doc_<id>, p.<page>].\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}\nAnswer:"
    )


def _citations(hits: list[Hit]) -> list[ChatCitation]:
    return [
        ChatCitation(doc_id=h.chunk.doc_id or "", page=h.chunk.page, chunk_text=h.chunk.text)
        for h in hits
    ]


def _generate_flan(prompt: str, max_new_tokens: int = 220) -> str:
    f = _flan()
    inputs = f.tok([prompt], return_tensors="pt", truncation=True, max_length=1024).to(f.device)
    with torch.no_grad():
        ids = f.mdl.generate(**inputs, max_new_tokens=max_new_tokens, num_beams=4)
    return f.tok.decode(ids[0], skip_special_tokens=True).strip()


def _generate_ollama(prompt: str) -> str:
    base = get_settings().ollama_url.rstrip("/")
    payload = {"model": OLLAMA_MODEL, "prompt": prompt, "stream": False}
    r = httpx.post(f"{base}/api/generate", json=payload, timeout=60)
    r.raise_for_status()
    return r.json().get("response", "").strip()


def generate_answer(question: str, hits: list[Hit], generator: str = "flan-t5") -> ChatAnswer:
    if not hits:
        return ChatAnswer(answer="No relevant context found.", citations=[], generator=generator)
    prompt = build_prompt(question, hits)
    if generator == "phi-3-ollama":
        if not ollama_available():
            generator = "flan-t5"
        else:
            text = _generate_ollama(prompt)
            return ChatAnswer(answer=text, citations=_citations(hits), generator="phi-3-ollama")
    text = _generate_flan(prompt)
    return ChatAnswer(answer=text, citations=_citations(hits), generator="flan-t5")
