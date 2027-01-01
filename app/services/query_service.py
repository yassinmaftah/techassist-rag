import logging

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.query import Query
from app.repositories import query_repository
from app.services.rag.pipeline import answer_question
from app.core.exceptions import AppError


logger = logging.getLogger(__name__)


def process_question(
    db: Session,
    user_id: int,
    question: str
):

    try:
        result = answer_question(question)

    except Exception as exc:
        logger.error(
            "RAG processing failed: %s",
            type(exc).__name__
        )
        raise AppError(
            503, "RAG service temporarily unavailable"
        ) from exc

    query = Query(
        user_id=user_id,
        question=question,
        answer=result["answer"],
        sources=result["sources"]
    )

    try:
        query_repository.create_query(db, query)
        db.commit()

    except SQLAlchemyError as exc:
        db.rollback()
        raise AppError(
            500, "Unable to save query"
        ) from exc

    db.refresh(query)

    return query


def get_history(
    db: Session,
    user_id: int,
    page: int,
    page_size: int
):

    offset = (page - 1) * page_size

    items, total = query_repository.get_history(
        db, user_id, offset, page_size
    )

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


def get_history_detail(
    db: Session,
    query_id: int,
    user_id: int
):

    query = query_repository.get_by_id(
        db, query_id, user_id
    )

    if query is None:
        raise AppError(404, "Query not found")

    return query