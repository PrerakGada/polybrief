from app.pipeline.relevance.lda import LdaScorer


CATS = [
    "Cats are domestic mammals known for hunting mice and purring loudly.",
    "Domestic cats sleep most of the day and groom themselves frequently.",
    "Quantum entanglement is a phenomenon in particle physics describing correlation.",
    "Particle physics studies subatomic interactions including the strong force.",
]


def test_lda_shape():
    m = LdaScorer(num_topics=2, passes=5, seed=0).pairwise(CATS)
    assert m.shape == (4, 4)


def test_topical_pairs_higher():
    # seed=42 picked because seed=0 lands LDA in a degenerate local optimum
    # on this tiny 4-doc corpus with gensim 4.4.0 (cats+phys1 collapse into
    # one topic, phys2 into the other). seeds 1/2/7/42 all converge cleanly.
    m = LdaScorer(num_topics=2, passes=10, seed=42).pairwise(CATS)
    assert m[0, 1] > m[0, 2]
    assert m[2, 3] > m[0, 2]
