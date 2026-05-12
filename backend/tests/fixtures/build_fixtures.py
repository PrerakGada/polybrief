"""Generates sample.pdf, sample.docx, corrupt.pdf, encrypted.pdf for tests."""
from pathlib import Path
import fitz
from docx import Document as Docx

HERE = Path(__file__).parent
TEXT = (HERE / "sample.txt").read_text()


def build_pdf(path: Path, text: str, encrypt: bool = False) -> None:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    if encrypt:
        doc.save(str(path), encryption=fitz.PDF_ENCRYPT_AES_256, user_pw="secret")
    else:
        doc.save(str(path))
    doc.close()


def build_docx(path: Path, text: str) -> None:
    d = Docx()
    for para in text.splitlines():
        d.add_paragraph(para)
    d.save(str(path))


def build_corrupt(path: Path) -> None:
    path.write_bytes(b"%PDF-1.4\nthis is not a real pdf\n")


if __name__ == "__main__":
    build_pdf(HERE / "sample.pdf", TEXT)
    build_docx(HERE / "sample.docx", TEXT)
    build_corrupt(HERE / "corrupt.pdf")
    build_pdf(HERE / "encrypted.pdf", TEXT, encrypt=True)
    print("fixtures built")
