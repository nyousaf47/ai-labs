import httpx
from fastapi.testclient import TestClient
from openai import APIConnectionError

import main
from ai_labs.models import Triage

# API tests with TestClient. triage() is replaced with a fake, so no Groq call and no key.
client = TestClient(main.app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_triage_returns_result(monkeypatch):
    def fake_triage(message: str) -> Triage:
        return Triage(category="billing", urgency="high", summary="Charged twice.")

    monkeypatch.setattr(main, "triage", fake_triage)
    response = client.post("/triage", json={"message": "I was charged twice."})
    assert response.status_code == 200
    assert response.json()["category"] == "billing"


def test_triage_empty_message():
    response = client.post("/triage", json={"message": ""})
    assert response.status_code == 422


def test_triage_service_down(monkeypatch):
    def fake_triage(message: str) -> Triage:
        raise APIConnectionError(request=httpx.Request("POST", "https://fake"))

    monkeypatch.setattr(main, "triage", fake_triage)
    response = client.post("/triage", json={"message": "Hello"})
    assert response.status_code == 503
