from functools import lru_cache
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM


MODEL_NAME = "sshleifer/distilbart-cnn-12-6"


def _device() -> str:
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


@lru_cache(maxsize=1)
def _model_and_tokenizer():
    tok = AutoTokenizer.from_pretrained(MODEL_NAME)
    mdl = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
    mdl.to(_device())
    mdl.eval()
    return tok, mdl


def summarize_to_target(text: str, min_words: int = 100, max_words: int = 150) -> str:
    tok, mdl = _model_and_tokenizer()
    inputs = tok([text], max_length=1024, truncation=True, return_tensors="pt").to(_device())
    # words ~= 0.75 * tokens; use a generous token window.
    min_len = max(60, int(min_words * 1.3))
    max_len = int(max_words * 1.6)
    with torch.no_grad():
        ids = mdl.generate(
            **inputs,
            min_length=min_len,
            max_length=max_len,
            num_beams=4,
            length_penalty=1.0,
            no_repeat_ngram_size=3,
        )
    out = tok.decode(ids[0], skip_special_tokens=True).strip()
    # post-trim to enforce the upper word bound exactly
    words = out.split()
    if len(words) > max_words:
        out = " ".join(words[:max_words]).rstrip(",;:") + "."
    return out
