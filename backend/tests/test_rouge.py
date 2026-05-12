from app.eval.rouge import score_pair, score_dataset


def test_score_pair_returns_three_scores():
    s = score_pair("the cat sat", "the cat sat")
    assert s["rouge1"] > 0.9
    assert s["rougeL"] > 0.9


def test_score_dataset_aggregates():
    items = [
        {"id": "a", "candidate": "cats are mammals", "reference": "cats are mammals"},
        {"id": "b", "candidate": "physics studies particles", "reference": "physics studies particles"},
    ]
    agg = score_dataset(items)
    assert agg["rouge1_avg"] > 0.9
