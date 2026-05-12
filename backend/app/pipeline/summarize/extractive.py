from sumy.nlp.tokenizers import Tokenizer
from sumy.parsers.plaintext import PlaintextParser
from sumy.summarizers.text_rank import TextRankSummarizer

import nltk


def _ensure_punkt() -> None:
    try:
        nltk.data.find("tokenizers/punkt")
    except LookupError:
        nltk.download("punkt", quiet=True)
    try:
        nltk.data.find("tokenizers/punkt_tab")
    except LookupError:
        try:
            nltk.download("punkt_tab", quiet=True)
        except Exception:
            pass


def textrank_sentences(text: str, k: int = 8) -> list[str]:
    _ensure_punkt()
    parser = PlaintextParser.from_string(text, Tokenizer("english"))
    summarizer = TextRankSummarizer()
    sents = list(summarizer(parser.document, k))
    if not sents:
        # fallback to first k sentences when textrank fails on tiny input
        from nltk.tokenize import sent_tokenize
        return sent_tokenize(text)[:k] or [text]
    return [str(s) for s in sents]
