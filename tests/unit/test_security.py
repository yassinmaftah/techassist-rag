import pytest

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)
from app.core.exceptions import AppError


def test_password_hashing():

    password = "TestPassword123"
    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong-password", hashed)


def test_valid_jwt():

    token = create_access_token(10)

    assert decode_access_token(token) == 10


def test_invalid_jwt():

    with pytest.raises(AppError) as exc:
        decode_access_token("invalid-token")

    assert exc.value.status_code == 401