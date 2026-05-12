"""Pre-download all models needed by PolyBrief so the first user action is instant.

Skips downloads that are already cached. Safe to re-run.
"""
from __future__ import annotations

import sys


MODELS = [
    ("sentence-transformers/all-MiniLM-L6-v2", "sentence-transformer"),
    ("sshleifer/distilbart-cnn-12-6", "seq2seq"),
    ("google/flan-t5-base", "seq2seq"),
]


def download_sentence_transformer(name: str) -> None:
    from sentence_transformers import SentenceTransformer
    SentenceTransformer(name)


def download_seq2seq(name: str) -> None:
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    AutoTokenizer.from_pretrained(name)
    AutoModelForSeq2SeqLM.from_pretrained(name)


def main() -> int:
    print("Preloading PolyBrief models (skipping any already cached)...")
    for i, (name, kind) in enumerate(MODELS, start=1):
        print(f"  [{i}/{len(MODELS)}] {name} ({kind}) ...", flush=True)
        try:
            if kind == "sentence-transformer":
                download_sentence_transformer(name)
            elif kind == "seq2seq":
                download_seq2seq(name)
            print(f"        ok")
        except Exception as e:
            print(f"        FAILED: {e}", file=sys.stderr)
            return 1
    print("All models ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
