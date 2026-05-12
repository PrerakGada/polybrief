import numpy as np
from app.pipeline.relevance.embeddings import EmbeddingScorer


CATS_DOCS = [
    "Cats are domestic mammals known for hunting mice and purring loudly.",
    "Domestic cats sleep most of the day and groom themselves frequently.",
    "Quantum entanglement is a phenomenon in particle physics describing correlation.",
]


def test_pairwise_matrix_shape_and_diagonal():
    s = EmbeddingScorer()
    m = s.pairwise(CATS_DOCS)
    assert m.shape == (3, 3)
    for i in range(3):
        assert m[i, i] > 0.99


def test_cats_pair_more_similar_than_cat_vs_physics():
    s = EmbeddingScorer()
    m = s.pairwise(CATS_DOCS)
    assert m[0, 1] > m[0, 2]
    assert m[0, 1] > 0.5
    assert m[0, 2] < 0.5
