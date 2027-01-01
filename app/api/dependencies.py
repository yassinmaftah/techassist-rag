from fastapi import Depends
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import decode_access_token
from app.core.exceptions import AppError
from app.repositories.user_repository import get_by_id


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials=Depends(bearer_scheme),
    db: Session = Depends(get_db)
):

    if credentials is None:
        raise AppError(
            401,
            "Authentication required",
            {"WWW-Authenticate": "Bearer"}
        )

    user_id = decode_access_token(credentials.credentials)

    user = get_by_id(db, user_id)

    if user is None:
        raise AppError(
            401,
            "Invalid user",
            {"WWW-Authenticate": "Bearer"}
        )

    if not user.is_active:
        raise AppError(403, "Account is inactive")

    return user