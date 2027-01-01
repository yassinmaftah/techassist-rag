from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.schemas.auth import UserRegister, UserLogin
from app.repositories import user_repository
from app.core.exceptions import AppError
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    DUMMY_HASH
)


def register_user(db: Session, data: UserRegister):

    email = str(data.email).lower()

    if user_repository.get_by_email(db, email):
        raise AppError(409, "Email already registered")

    user = User(
        email=email,
        hashed_password=hash_password(data.password)
    )

    try:
        user_repository.create_user(db, user)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AppError(409, "Email already registered") from exc

    db.refresh(user)

    return user


def login_user(db: Session, data: UserLogin):

    user = user_repository.get_by_email(
        db, str(data.email).lower()
    )

    hashed = user.hashed_password if user else DUMMY_HASH
    valid_password = verify_password(data.password, hashed)

    if not user or not valid_password:
        raise AppError(
            401,
            "Invalid credentials",
            {"WWW-Authenticate": "Bearer"}
        )

    if not user.is_active:
        raise AppError(403, "Account is inactive")

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer"
    }