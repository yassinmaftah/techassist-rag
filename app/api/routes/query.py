from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.schemas.query import (
    QueryCreate,
    QueryResponse,
    HistoryResponse
)
from app.services import query_service


router = APIRouter(tags=["RAG and History"])


@router.post("/query", response_model=QueryResponse)
def ask_question(
    data: QueryCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return query_service.process_question(
        db, user.id, data.question
    )


@router.get("/history", response_model=HistoryResponse)
def history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return query_service.get_history(
        db, user.id, page, page_size
    )


@router.get("/history/{query_id}", response_model=QueryResponse)
def history_detail(
    query_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return query_service.get_history_detail(
        db, query_id, user.id
    )