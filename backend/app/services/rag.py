"""Cœur du système RAG (Retrieval-Augmented Generation) :
1. Ingestion : extraire -> découper -> vectoriser -> enregistrer
2. Question  : vectoriser -> recherche sémantique -> construire le contexte -> générer
"""
import time
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..models import Chunk, Document, QueryLog
from . import embeddings, llm
from .chunking import chunk_pages
from .extraction import extract_pages

NOT_FOUND = "Je ne trouve pas cette information dans les documents fournis."


@dataclass
class RetrievedChunk:
    number: int
    document_id: int
    filename: str
    page: int
    content: str
    score: float


def ingest_document(db: Session, filename: str, content_type: str, data: bytes) -> Document:
    settings = get_settings()
    pages = extract_pages(filename, data)
    if not pages:
        raise ValueError("Aucun texte trouvé dans ce fichier (PDF numérisé ? essaie un PDF texte).")

    pieces = chunk_pages(pages, settings.chunk_size, settings.chunk_overlap)
    vectors = embeddings.embed_texts([p.content for p in pieces])

    doc = Document(
        filename=filename,
        content_type=content_type or "application/octet-stream",
        size_bytes=len(data),
        n_pages=max(p.number for p in pages),
        n_chunks=len(pieces),
    )
    doc.chunks = [
        Chunk(chunk_index=p.index, page=p.page, content=p.content, embedding=v)
        for p, v in zip(pieces, vectors)
    ]
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


def retrieve(db: Session, question: str, k: int, document_ids: list[int] | None = None) -> list[RetrievedChunk]:
    qvec = embeddings.embed_query(question)
    distance = Chunk.embedding.cosine_distance(qvec).label("distance")
    stmt = (
        select(Chunk, Document.filename, distance)
        .join(Document, Document.id == Chunk.document_id)
        .order_by(distance)
        .limit(k)
    )
    if document_ids:
        stmt = stmt.where(Chunk.document_id.in_(document_ids))

    results = []
    for i, (chunk, filename, dist) in enumerate(db.execute(stmt).all(), start=1):
        results.append(RetrievedChunk(
            number=i,
            document_id=chunk.document_id,
            filename=filename,
            page=chunk.page,
            content=chunk.content,
            score=round(1 - float(dist), 4),  # similarité cosinus
        ))
    return results


def build_context(chunks: list[RetrievedChunk]) -> str:
    return "\n\n".join(
        f'<extrait numero="{c.number}" source="{c.filename}" page="{c.page}">\n{c.content}\n</extrait>'
        for c in chunks
    )


def answer_question(db: Session, question: str, document_ids: list[int] | None = None) -> dict:
    settings = get_settings()
    start = time.perf_counter()

    chunks = retrieve(db, question, settings.top_k, document_ids)
    answer = llm.generate(question, build_context(chunks)) if chunks else NOT_FOUND

    latency_ms = int((time.perf_counter() - start) * 1000)
    sources = [
        {
            "number": c.number,
            "document_id": c.document_id,
            "filename": c.filename,
            "page": c.page,
            "excerpt": c.content[:400],
            "score": c.score,
        }
        for c in chunks
    ]
    db.add(QueryLog(question=question, answer=answer, sources=sources, latency_ms=latency_ms))
    db.commit()
    return {"answer": answer, "sources": sources, "latency_ms": latency_ms}
