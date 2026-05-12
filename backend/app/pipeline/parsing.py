from dataclasses import dataclass
from pathlib import Path
import fitz
from docx import Document as Docx


class ParseError(Exception):
    pass


@dataclass
class ParseResult:
    text: str
    n_pages: int
    n_words: int
    mime: str


def _parse_pdf(path: Path) -> ParseResult:
    try:
        doc = fitz.open(str(path))
    except Exception as e:
        raise ParseError(f"unreadable pdf: {e}") from e
    if doc.needs_pass:
        doc.close()
        raise ParseError("pdf is encrypted/password-protected")
    pages = []
    for page in doc:
        pages.append(page.get_text())
    doc.close()
    text = "\n".join(pages).strip()
    if not text:
        raise ParseError("pdf has no extractable text")
    return ParseResult(text=text, n_pages=len(pages), n_words=len(text.split()), mime="application/pdf")


def _parse_docx(path: Path) -> ParseResult:
    try:
        d = Docx(str(path))
    except Exception as e:
        raise ParseError(f"unreadable docx: {e}") from e
    text = "\n".join(p.text for p in d.paragraphs if p.text)
    if not text.strip():
        raise ParseError("docx has no extractable text")
    return ParseResult(
        text=text,
        n_pages=max(1, len(text) // 3000),
        n_words=len(text.split()),
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


def _parse_txt(path: Path) -> ParseResult:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="latin-1", errors="replace")
    text = text.strip()
    if not text:
        raise ParseError("txt is empty")
    return ParseResult(text=text, n_pages=1, n_words=len(text.split()), mime="text/plain")


def parse_document(path: Path) -> ParseResult:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return _parse_pdf(path)
    if ext == ".docx":
        return _parse_docx(path)
    if ext == ".txt":
        return _parse_txt(path)
    raise ParseError(f"unsupported format: {ext}")
