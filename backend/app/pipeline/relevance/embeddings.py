from functools import lru_cache
import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _model() -> SentenceTransformer:
    return SentenceTransformer(MODEL_NAME)


class EmbeddingScorer:
    name = "m1_embeddings"
    threshold = 0.55

    def embed(self, texts: list[str]) -> np.ndarray:
        vecs = _model().encode(texts, normalize_embeddings=True, show_progress_bar=False)
        return np.asarray(vecs, dtype=np.float32)

    def pairwise(self, texts: list[str]) -> np.ndarray:
        v = self.embed(texts)
        return v @ v.T
