from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.query import Query


def create_query(db: Session, query: Query) -> Query:
    db.add(query)
    return query


def get_history(
    db: Session,
    user_id: int,
    offset: int,
    limit: int
):

    statement = (
        select(Query)
        .where(Query.user_id == user_id)
        .order_by(Query.created_at.desc(), Query.id.desc())
        .offset(offset)
        .limit(limit)
    )

    items = db.scalars(statement).all()

    total = db.scalar(
        select(func.count())
        .select_from(Query)
        .where(Query.user_id == user_id)
    )

    return items, total or 0


def get_by_id(
    db: Session,
    query_id: int,
    user_id: int
):

    return db.scalar(
        select(Query).where(
            Query.id == query_id,
            Query.user_id == user_id
        )
    )