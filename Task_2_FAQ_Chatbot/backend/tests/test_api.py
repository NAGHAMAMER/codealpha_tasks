import pytest
from fastapi.testclient import TestClient

from main import create_app


class FakeMatcher:
    def __init__(self):
        self.messages = []

    def match(self, message):
        self.messages.append(message)
        if message == "invalid":
            raise ValueError("Please shorten the question.")
        if message == "failure":
            raise RuntimeError("private database details")
        matched = message == "What is AI?"
        return {
            "matched": matched,
            "answer": "Artificial intelligence." if matched else "Please rephrase your question.",
            "matched_question": "What is artificial intelligence?" if matched else None,
            "faq_id": "ai_definition" if matched else None,
            "category": "AI foundations" if matched else None,
            "similarity": 0.9 if matched else 0.1,
        }


@pytest.fixture
def client():
    with TestClient(create_app(FakeMatcher)) as test_client:
        yield test_client


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_match_and_trim(client):
    response = client.post("/chat", json={"message": "  What is AI?  "})
    assert response.status_code == 200
    assert response.json()["faq_id"] == "ai_definition"


def test_fallback(client):
    response = client.post("/chat", json={"message": "Where can I buy pizza?"})
    assert response.status_code == 200
    assert response.json()["matched"] is False
    assert response.json()["faq_id"] is None


@pytest.mark.parametrize("payload", [
    {}, {"message": ""}, {"message": "   "}, {"message": "a" * 501},
    {"message": None}, {"message": 123}, {"message": ["AI"]},
    {"message": "AI", "unknown": True},
])
def test_invalid_payload(client, payload):
    assert client.post("/chat", json=payload).status_code == 422


def test_matcher_validation(client):
    assert client.post("/chat", json={"message": "invalid"}).status_code == 422


def test_failure_does_not_leak_details(client):
    response = client.post("/chat", json={"message": "failure"})
    assert response.status_code == 503
    assert "private" not in response.text


def test_matcher_created_once():
    instances = []

    def factory():
        instance = FakeMatcher()
        instances.append(instance)
        return instance

    with TestClient(create_app(factory)) as client:
        client.post("/chat", json={"message": "first"})
        client.post("/chat", json={"message": "second"})
    assert len(instances) == 1
    assert instances[0].messages == ["first", "second"]
