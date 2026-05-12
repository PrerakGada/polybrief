from pathlib import Path
import tempfile
from app.pipeline.rag.chunker import Chunk
from app.pipeline.rag.index import FaissIndex


CHUNKS = [
    Chunk(text="Cats purr when content.", start_word=0, end_word=4, doc_id="d1", page=1),
    Chunk(text="Quantum entanglement links particles.", start_word=0, end_word=4, doc_id="d2", page=1),
    Chunk(text="Domestic cats hunt mice and rodents.", start_word=0, end_word=5, doc_id="d1", page=2),
]


def test_save_load_search(tmp_path: Path):
    idx = FaissIndex.build(CHUNKS)
    idx.save(tmp_path)

    loaded = FaissIndex.load(tmp_path)
    hits = loaded.search("Do cats hunt rodents?", k=2)
    assert len(hits) == 2
    top_texts = [h.chunk.text for h in hits]
    assert any("hunt" in t for t in top_texts)
