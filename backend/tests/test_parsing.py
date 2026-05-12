import pytest
from app.pipeline.parsing import parse_document, ParseError


def test_parses_txt(fixtures_dir):
    res = parse_document(fixtures_dir / "sample.txt")
    assert "Cats" in res.text
    assert res.n_words > 10
    assert res.n_pages == 1


def test_parses_pdf(fixtures_dir):
    res = parse_document(fixtures_dir / "sample.pdf")
    assert "Cats" in res.text
    assert res.n_pages == 1


def test_parses_docx(fixtures_dir):
    res = parse_document(fixtures_dir / "sample.docx")
    assert "Cats" in res.text


def test_corrupt_pdf_raises(fixtures_dir):
    with pytest.raises(ParseError):
        parse_document(fixtures_dir / "corrupt.pdf")


def test_encrypted_pdf_raises(fixtures_dir):
    with pytest.raises(ParseError) as ei:
        parse_document(fixtures_dir / "encrypted.pdf")
    assert "encrypted" in str(ei.value).lower() or "password" in str(ei.value).lower()
