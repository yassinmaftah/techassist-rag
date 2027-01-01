from sqlalchemy import update

from app.models.user import User
from app.services import query_service


def register_and_login(client, email):

    data = {
        "email": email,
        "password": "TestPassword123"
    }

    response = client.post("/auth/register", json=data)
    assert response.status_code == 201

    response = client.post("/auth/login", json=data)
    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_auth_flow(client, test_engine):

    headers = register_and_login(client, "user@example.com")

    assert client.get("/auth/me", headers=headers).status_code == 200
    assert client.get("/auth/me").status_code == 401

    duplicate = client.post("/auth/register", json={
        "email": "user@example.com",
        "password": "TestPassword123"
    })

    assert duplicate.status_code == 409

    invalid = client.post("/auth/login", json={
        "email": "user@example.com",
        "password": "wrong-password"
    })

    assert invalid.status_code == 401

    with test_engine.begin() as connection:
        connection.execute(
            update(User).values(is_active=False)
        )

    assert client.get("/auth/me", headers=headers).status_code == 403


def test_history_isolation(client):

    headers_a = register_and_login(client, "a@example.com")
    headers_b = register_and_login(client, "b@example.com")

    response = client.post(
        "/query",
        json={"question": "How to fix Wi-Fi?"},
        headers=headers_a
    )

    assert response.status_code == 200

    query_id = response.json()["id"]

    client.post(
        "/query",
        json={"question": "How to fix a printer?"},
        headers=headers_a
    )

    history = client.get(
        "/history?page=1&page_size=1",
        headers=headers_a
    )

    assert history.status_code == 200
    assert history.json()["total"] == 2
    assert len(history.json()["items"]) == 1

    detail = client.get(
        f"/history/{query_id}",
        headers=headers_a
    )

    assert detail.status_code == 200
    assert detail.json()["sources"][0]["document"] == "manual.pdf"

    history_b = client.get("/history", headers=headers_b)

    assert history_b.json()["total"] == 0

    forbidden = client.get(
        f"/history/{query_id}",
        headers=headers_b
    )

    assert forbidden.status_code == 404


def test_unauthenticated_query(client):

    response = client.post(
        "/query",
        json={"question": "Network issue"}
    )

    assert response.status_code == 401


def test_invalid_input(client):

    headers = register_and_login(client, "test@example.com")

    response = client.post(
        "/query",
        json={"question": " "},
        headers=headers
    )

    assert response.status_code == 422

    assert client.get(
        "/history?page=0", headers=headers
    ).status_code == 422


def test_rag_failure(client, monkeypatch):

    headers = register_and_login(client, "test@example.com")

    def fail(question):
        raise RuntimeError("Test RAG error")

    monkeypatch.setattr(query_service, "answer_question", fail)

    response = client.post(
        "/query",
        json={"question": "Network problem"},
        headers=headers
    )

    assert response.status_code == 503

    history = client.get("/history", headers=headers)

    assert history.json()["total"] == 0