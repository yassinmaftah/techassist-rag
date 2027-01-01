import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.db.base import Base
from app.db.session import get_db
from app.services import query_service
from app.main import app as fastapi_app


@pytest.fixture(scope="session")
def test_engine():

    url = make_url(settings.database_url).set(
        database="techassist_test"
    )

    engine = create_engine(url)

    Base.metadata.create_all(engine)

    yield engine

    engine.dispose()


@pytest.fixture
def client(test_engine, monkeypatch):

    with test_engine.begin() as connection:
        connection.execute(
            text("TRUNCATE TABLE queries, users RESTART IDENTITY")
        )

    TestSession = sessionmaker(
        bind=test_engine,
        expire_on_commit=False
    )

    def override_get_db():
        with TestSession() as db:
            yield db

    fastapi_app.dependency_overrides[get_db] = override_get_db

    monkeypatch.setattr(
        query_service,
        "answer_question",
        lambda question: {
            "answer": "Test answer [S1]",
            "sources": [{
                "id": "S1",
                "document": "manual.pdf",
                "page_start": "10",
                "page_end": "11"
            }]
        }
    )

    try:
        with TestClient(fastapi_app) as test_client:
            yield test_client
    finally:
        fastapi_app.dependency_overrides.pop(get_db, None)