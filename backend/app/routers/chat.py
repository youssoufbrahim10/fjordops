from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Chunk, Document, QueryLog
from ..schemas import AskIn, AskOut, StatsOut
from ..services.rag import answer_question

router = APIRouter(prefix="/api", tags=["Assistant"])


@router.post("/ask", response_model=AskOut)
def ask(payload: AskIn, db: Session = Depends(get_db)):
    try:
        return answer_question(db, payload.question.strip(), payload.document_ids)
    except RuntimeError as e:  # clé API manquante, fournisseur mal configuré...
        raise HTTPException(503, str(e))


@router.get("/stats", response_model=StatsOut)
def stats(db: Session = Depends(get_db)):
    return StatsOut(
        documents=db.scalar(select(func.count(Document.id))) or 0,
        chunks=db.scalar(select(func.count(Chunk.id))) or 0,
        questions=db.scalar(select(func.count(QueryLog.id))) or 0,
        avg_latency_ms=round(db.scalar(select(func.avg(QueryLog.latency_ms))) or 0, 1),
    )
