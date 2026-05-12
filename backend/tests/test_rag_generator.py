import pytest
from app.pipeline.rag.generator import (
    build_prompt, list_generators, ollama_available,
)
from app.pipeline.rag.chunker import Chunk
from app.pipeline.rag.index import Hit


def test_build_prompt_includes_citations():
    hits = [
        Hit(chunk=Chunk(text="Cats purr.", start_word=0, end_word=1, doc_id="d1", page=1), score=0.9),
        Hit(chunk=Chunk(text="Cats hunt.", start_word=0, end_word=1, doc_id="d1", page=2), score=0.8),
    ]
    prompt = build_prompt("Do cats hunt?", hits)
    assert "[doc_d1, p.1]" in prompt
    assert "[doc_d1, p.2]" in prompt
    assert "Do cats hunt?" in prompt


def test_list_generators_contains_flan_t5():
    gens = list_generators()
    assert "flan-t5" in {g["id"] for g in gens}
    # phi-3 listed only when ollama is up; we just assert the entry is well-formed if present
    for g in gens:
        assert "id" in g and "available" in g


@pytest.mark.skipif(
    not __import__("os").environ.get("RUN_MODEL_TESTS"),
    reason="opt-in via RUN_MODEL_TESTS=1",
)
def test_flan_t5_answers_about_known_context():
    from app.pipeline.rag.generator import generate_answer
    hits = [
        Hit(chunk=Chunk(text="Cats are mammals that hunt mice.", start_word=0, end_word=6, doc_id="d1", page=1), score=0.95),
    ]
    out = generate_answer("What do cats hunt?", hits, generator="flan-t5")
    assert "mice" in out.answer.lower() or "mouse" in out.answer.lower()
    assert any(c.doc_id == "d1" for c in out.citations)
