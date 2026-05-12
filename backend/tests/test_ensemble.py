import numpy as np
from app.pipeline.relevance.ensemble import (
    EnsembleResult, run_ensemble, vote_matrix
)


def test_vote_majority_logic():
    # Two methods say same, one says diff -> majority same.
    m1 = np.array([[1.0, 0.9], [0.9, 1.0]])  # > 0.55
    m2 = np.array([[1.0, 0.5], [0.5, 1.0]])  # > 0.40
    m3 = np.array([[1.0, 0.2], [0.2, 1.0]])  # < 0.35
    final = vote_matrix(m1, m2, m3, thresholds=(0.55, 0.40, 0.35))
    assert final[0, 1] == 1
    assert final[1, 0] == 1


def test_run_ensemble_on_cats_vs_physics():
    # Sentences are intentionally longer than the plan's draft because the
    # TF-IDF (M2 threshold 0.40) and LDA (M3 threshold 0.35) methods can't
    # cross their cosine thresholds on single short sentences. The design
    # targets paragraph-scale docs from real PDFs.
    texts = [
        "Cats are domestic mammals that purr and hunt mice. Cats are skilled hunters and popular companions in households worldwide.",
        "Domestic cats are popular companions and skilled hunters. Cats purr, hunt mice, and live as mammals in homes.",
        "Quantum entanglement links particles across space. Physics studies subatomic interactions and the strong force in particle accelerators.",
    ]
    res: EnsembleResult = run_ensemble(texts)
    assert res.final.shape == (3, 3)
    assert res.final[0, 1] == 1
    assert res.final[0, 2] == 0
    assert res.weighted.shape == (3, 3)
