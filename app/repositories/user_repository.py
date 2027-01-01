from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


def get_by_email(db: Session, email: str):
    return db.scalar(
        select(User).where(User.email == email)
    )


def get_by_id(db: Session, user_id: int):
    return db.get(User, user_id)


def create_user(db: Session, user: User) -> User:
    db.add(user)
    return user