"""Découpage du texte en passages qui se chevauchent légèrement.

Le chevauchement évite de couper une idée importante en deux morceaux
qui ne seraient jamais retrouvés ensemble.
"""
import re
from dataclasses import dataclass

from .extraction import Page


@dataclass
class TextChunk:
    index: int
    page: int
    content: str


def _normalize(text: str) -> str:
    text = text.replace("\r", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_text(text: str, size: int, overlap: int) -> list[str]:
    """Découpe en morceaux d'environ `size` caractères en coupant de préférence
    à une fin de paragraphe ou de phrase."""
    if overlap >= size:
        raise ValueError("overlap doit être plus petit que size")
    text = _normalize(text)
    if len(text) <= size:
        return [text] if text else []

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            window = text[start:end]
            # Cherche la meilleure coupure dans la 2e moitié de la fenêtre
            for sep in ("\n\n", "\n", ". ", "? ", "! ", "; ", ", ", " "):
                cut = window.rfind(sep, size // 2)
                if cut != -1:
                    end = start + cut + len(sep)
                    break
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


def chunk_pages(pages: list[Page], size: int, overlap: int) -> list[TextChunk]:
    result: list[TextChunk] = []
    for page in pages:
        for piece in split_text(page.text, size, overlap):
            result.append(TextChunk(index=len(result), page=page.number, content=piece))
    return result
