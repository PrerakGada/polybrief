from app.pipeline.relevance.tfidf import TfidfScorer


CATS = [
    "Cats are domestic mammals known for hunting mice and purring loudly.",
    "Domestic cats sleep most of the day and groom themselves frequently.",
    "Quantum entanglement is a phenomenon in particle physics describing correlation.",
]


def test_tfidf_matrix_shape():
    m = TfidfScorer().pairwise(CATS)
    assert m.shape == (3, 3)


def test_cats_pair_more_similar_than_cat_vs_physics():
    m = TfidfScorer().pairwise(CATS)
    assert m[0, 1] > m[0, 2]
    assert m[0, 2] < 0.2
