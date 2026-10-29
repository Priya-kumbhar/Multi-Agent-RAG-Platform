from fastapi.testclient import TestClient
from backend.api.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_query_endpoint_empty_question():
    response = client.post(
        "/query",
        json={
            "question": "",
            "user_id": "user-1",
        },
    )
    assert response.status_code == 400  


def test_query_returns_answer_and_citations():
    response = client.post(
        "/query",
        json={
            "question": "What is the refund policy?",
            "user_id": "user-alice",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert "answer" in body
    assert "citations" in body
    assert isinstance(body["citations"], list)
