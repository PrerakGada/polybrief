from app.pipeline.summarize.extractive import textrank_sentences


DOC = """
Cats are small domesticated carnivores. They live alongside humans for thousands of years.
Most cats spend their time sleeping. They are skilled at hunting small prey.
Many breeds exist with various coat patterns. Adoption of cats remains popular worldwide.
"""


def test_returns_exact_count():
    out = textrank_sentences(DOC, k=3)
    assert len(out) == 3
    for s in out:
        assert s.strip().endswith(".")


def test_does_not_explode_on_short_input():
    out = textrank_sentences("Cats sleep.", k=3)
    assert len(out) >= 1
