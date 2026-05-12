from app.pipeline.rag.chunker import chunk_text


SAMPLE = " ".join(["alpha"] * 1500)


def test_chunks_have_overlap():
    chunks = chunk_text(SAMPLE, chunk_words=200, overlap_words=50)
    assert len(chunks) >= 7
    a = chunks[0].text.split()
    b = chunks[1].text.split()
    assert a[-50:] == b[:50]


def test_chunks_cover_full_text():
    chunks = chunk_text(SAMPLE, chunk_words=200, overlap_words=50)
    # last chunk ends near total length
    assert chunks[-1].end_word >= 1499


def test_metadata_offsets():
    chunks = chunk_text(SAMPLE, chunk_words=200, overlap_words=50)
    for c in chunks:
        assert c.start_word < c.end_word
