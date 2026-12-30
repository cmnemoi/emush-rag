from typing import cast

from fastapi.testclient import TestClient

from emush_rag import __version__
from emush_rag.api.main import app
from emush_rag.ports.clock import Clock
from emush_rag.services import get
from tests.test_doubles import FakeClock

client = TestClient(app)


def test_main():
    response = client.get("/")
    assert response.status_code == 200


def test_rate_limiting():
    """Test that the API enforces rate limiting"""
    # Should allow 100 requests per minute
    for _ in range(100):
        assert ask_question().status_code == 200

    # The next request should be rate limited
    response = ask_question()
    assert response.status_code == 429
    assert "Too many requests" in response.json()["detail"]

    # Advance time by 60 seconds to reset the rate limit window
    cast(FakeClock, get(Clock)).advance(60)

    # Should be able to make requests again
    response = ask_question()
    assert response.status_code == 200
    assert "answer" in response.json()


def test_version_endpoint():
    response = client.get("/api/version")
    assert response.status_code == 200
    assert response.json() == {"version": __version__}


def test_questions_endpoint():
    """Test that the questions endpoint returns a valid response"""
    assert ask_question().status_code == 200


def ask_question():
    return client.post("/api/questions", json={"question": "What is eMush?", "chat_history": []})
