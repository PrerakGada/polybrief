import pytest
from app.pipeline.summarize.abstractive import summarize_to_target


pytestmark = pytest.mark.skipif(
    not __import__("os").environ.get("RUN_MODEL_TESTS"),
    reason="opt-in via RUN_MODEL_TESTS=1",
)


LONG = (
    "Cats are small carnivorous mammals that have lived alongside humans for thousands of years. "
    "They are valued for companionship and for hunting rodents. Modern breeds vary in coat color, "
    "size, and temperament. Adoption from shelters is the most common path to owning a cat. "
    "Veterinary care, regular feeding, and clean litter are essential responsibilities. "
) * 4


def test_summary_in_target_window():
    out = summarize_to_target(LONG, min_words=100, max_words=150)
    n = len(out.split())
    assert 80 <= n <= 170
