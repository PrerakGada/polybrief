from dataclasses import dataclass
import numpy as np

from app.pipeline.relevance.embeddings import EmbeddingScorer
from app.pipeline.relevance.tfidf import TfidfScorer
from app.pipeline.relevance.lda import LdaScorer


@dataclass
class EnsembleResult:
    m1: np.ndarray
    m2: np.ndarray
    m3: np.ndarray
    votes: np.ndarray
    final: np.ndarray
    weighted: np.ndarray


def vote_matrix(
    m1: np.ndarray, m2: np.ndarray, m3: np.ndarray,
    thresholds: tuple[float, float, float],
) -> np.ndarray:
    t1, t2, t3 = thresholds
    v1 = (m1 > t1).astype(np.int8)
    v2 = (m2 > t2).astype(np.int8)
    v3 = (m3 > t3).astype(np.int8)
    votes = v1 + v2 + v3
    final = (votes >= 2).astype(np.int8)
    n = m1.shape[0]
    for i in range(n):
        final[i, i] = 1
        votes[i, i] = 3
    return final


def run_ensemble(texts: list[str]) -> EnsembleResult:
    e = EmbeddingScorer()
    t = TfidfScorer()
    l = LdaScorer()
    m1 = e.pairwise(texts)
    m2 = t.pairwise(texts)
    m3 = l.pairwise(texts)
    thresholds = (e.threshold, t.threshold, l.threshold)
    v1 = (m1 > thresholds[0]).astype(np.int8)
    v2 = (m2 > thresholds[1]).astype(np.int8)
    v3 = (m3 > thresholds[2]).astype(np.int8)
    votes = v1 + v2 + v3
    final = vote_matrix(m1, m2, m3, thresholds)
    # equal-weight average for the heatmap
    weighted = (m1 + m2 + m3) / 3.0
    return EnsembleResult(m1=m1, m2=m2, m3=m3, votes=votes, final=final, weighted=weighted)
