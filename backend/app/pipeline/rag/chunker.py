from dataclasses import dataclass


@dataclass
class Chunk:
    text: str
    start_word: int
    end_word: int
    doc_id: str | None = None
    page: int | None = None


def chunk_text(
    text: str,
    chunk_words: int = 200,
    overlap_words: int = 50,
    doc_id: str | None = None,
) -> list[Chunk]:
    if overlap_words >= chunk_words:
        raise ValueError("overlap must be less than chunk_words")
    words = text.split()
    if not words:
        return []
    step = chunk_words - overlap_words
    out: list[Chunk] = []
    i = 0
    while i < len(words):
        end = min(i + chunk_words, len(words))
        out.append(Chunk(
            text=" ".join(words[i:end]),
            start_word=i,
            end_word=end - 1,
            doc_id=doc_id,
        ))
        if end == len(words):
            break
        i += step
    return out
