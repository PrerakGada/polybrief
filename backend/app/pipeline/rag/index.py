from dataclasses import dataclass
from pathlib import Path
import json
import numpy as np
import faiss

from app.pipeline.rag.chunker import Chunk
from app.pipeline.relevance.embeddings import EmbeddingScorer


@dataclass
class Hit:
    chunk: Chunk
    score: float


class FaissIndex:
    def __init__(self, index: faiss.Index, chunks: list[Chunk], scorer: EmbeddingScorer) -> None:
        self.index = index
        self.chunks = chunks
        self.scorer = scorer

    @classmethod
    def build(cls, chunks: list[Chunk]) -> "FaissIndex":
        scorer = EmbeddingScorer()
        if not chunks:
            raise ValueError("no chunks to index")
        vecs = scorer.embed([c.text for c in chunks])
        dim = vecs.shape[1]
        index = faiss.IndexFlatIP(dim)
        index.add(vecs)
        return cls(index, chunks, scorer)

    def save(self, dir_path: Path) -> None:
        dir_path.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(dir_path / "index.bin"))
        meta = [
            dict(
                text=c.text,
                start_word=c.start_word,
                end_word=c.end_word,
                doc_id=c.doc_id,
                page=c.page,
            )
            for c in self.chunks
        ]
        (dir_path / "chunks.json").write_text(json.dumps(meta))

    @classmethod
    def load(cls, dir_path: Path) -> "FaissIndex":
        index = faiss.read_index(str(dir_path / "index.bin"))
        meta = json.loads((dir_path / "chunks.json").read_text())
        chunks = [Chunk(**m) for m in meta]
        return cls(index, chunks, EmbeddingScorer())

    def search(self, query: str, k: int = 5) -> list[Hit]:
        q = self.scorer.embed([query])
        scores, ids = self.index.search(q, min(k, len(self.chunks)))
        out: list[Hit] = []
        for s, i in zip(scores[0], ids[0]):
            if i == -1:
                continue
            out.append(Hit(chunk=self.chunks[int(i)], score=float(s)))
        return out
