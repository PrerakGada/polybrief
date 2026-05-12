from rouge_score import rouge_scorer


_SCORER = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)


def score_pair(candidate: str, reference: str) -> dict:
    s = _SCORER.score(reference, candidate)
    return {
        "rouge1": s["rouge1"].fmeasure,
        "rouge2": s["rouge2"].fmeasure,
        "rougeL": s["rougeL"].fmeasure,
    }


def score_dataset(items: list[dict]) -> dict:
    per = []
    r1 = r2 = rl = 0.0
    for it in items:
        s = score_pair(it["candidate"], it["reference"])
        per.append({"id": it["id"], **s})
        r1 += s["rouge1"]
        r2 += s["rouge2"]
        rl += s["rougeL"]
    n = max(1, len(items))
    return {
        "per_doc": per,
        "rouge1_avg": r1 / n,
        "rouge2_avg": r2 / n,
        "rougeL_avg": rl / n,
    }
