"""Extraction du texte des fichiers, page par page."""
import io
from dataclasses import dataclass

from docx import Document as DocxDocument
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


class UnsupportedFileError(ValueError):
    pass


@dataclass
class Page:
    number: int
    text: str


def extract_pages(filename: str, data: bytes) -> list[Page]:
    """Retourne la liste des pages (numérotées à partir de 1) avec leur texte."""
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in SUPPORTED_EXTENSIONS:
        raise UnsupportedFileError(
            f"Format non supporté ({ext or 'aucune extension'}). "
            f"Formats acceptés : {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    if ext == ".pdf":
        reader = PdfReader(io.BytesIO(data))
        pages = [Page(i + 1, (p.extract_text() or "").strip()) for i, p in enumerate(reader.pages)]
    elif ext == ".docx":
        doc = DocxDocument(io.BytesIO(data))
        text = "\n".join(p.text for p in doc.paragraphs)
        # Les tableaux contiennent souvent l'information la plus utile
        for table in doc.tables:
            for row in table.rows:
                text += "\n" + " | ".join(cell.text.strip() for cell in row.cells)
        pages = [Page(1, text.strip())]
    else:  # .txt, .md
        pages = [Page(1, data.decode("utf-8", errors="replace").strip())]

    return [p for p in pages if p.text]
