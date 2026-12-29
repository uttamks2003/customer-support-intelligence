import pytest
from fastapi.testclient import TestClient

NEW_TICKET = {
    "ticket_id": "T100",
    "customer_name": "Test User",
    "subject": "Test subject",
    "message": "Test message body.",
    "category": "technical",
    "status": "open",
    "priority": "high",
    "created_at": "2026-12-01",
}


@pytest.fixture
def client():
    from app.database import Base, engine
    from app.main import app

    # Start every test from empty tables; lifespan recreates and reseeds them
    Base.metadata.drop_all(bind=engine)
    with TestClient(app) as c:
        yield c


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_seed_loads_valid_sample_tickets(client):
    ids = [t["ticket_id"] for t in client.get("/tickets").json()]
    assert len(ids) == 9
    assert "T001" in ids
    assert "T009" not in ids


def test_get_ticket(client):
    response = client.get("/tickets/T001")
    assert response.status_code == 200
    assert response.json()["category"] == "billing"


def test_create_returns_201(client):
    assert client.post("/tickets", json=NEW_TICKET).status_code == 201


def test_duplicate_returns_409(client):
    client.post("/tickets", json=NEW_TICKET)
    assert client.post("/tickets", json=NEW_TICKET).status_code == 409


def test_missing_ticket_returns_404(client):
    assert client.get("/tickets/T999").status_code == 404


def test_invalid_priority_returns_422(client):
    response = client.post("/tickets", json={**NEW_TICKET, "priority": "urgent"})
    assert response.status_code == 422


def test_filter_by_status(client):
    rows = client.get("/tickets", params={"status": "closed"}).json()
    assert rows, "expected at least one closed ticket in the sample data"
    assert all(t["status"] == "closed" for t in rows)


def test_filter_by_category_and_priority(client):
    rows = client.get(
        "/tickets", params={"category": "billing", "priority": "high"}
    ).json()
    assert all(t["category"] == "billing" and t["priority"] == "high" for t in rows)


def test_patch_updates_status(client):
    response = client.patch("/tickets/T001", json={"status": "closed"})
    assert response.status_code == 200
    assert response.json()["status"] == "closed"


def test_patch_rejects_invalid_value(client):
    response = client.patch("/tickets/T001", json={"priority": "urgent"})
    assert response.status_code == 422


def test_ticket_persists_across_restarts(client):
    from app.main import app

    client.post("/tickets", json=NEW_TICKET)

    # A fresh startup against the same database should still have the ticket
    with TestClient(app) as restarted:
        assert restarted.get("/tickets/T100").status_code == 200

def test_triage_endpoint_returns_result(client, monkeypatch):
    from app import main
    from app.llm_triage import TriageResult

    def fake_triage(text):
        return TriageResult(
            category="billing",
            sentiment="negative",
            priority="high",
            draft_reply="We are looking into it.",
            source="llm",
        )

    monkeypatch.setattr(main, "triage_ticket", fake_triage)
    response = client.post("/triage", json={"text": "I was charged twice"})
    assert response.status_code == 200
    assert response.json()["source"] == "llm"


def test_triage_rejects_empty_text(client):
    assert client.post("/triage", json={"text": ""}).status_code == 422

def test_ask_endpoint_returns_answer_and_sources(client, monkeypatch):
    from app import main

    def fake_answer(question, index):
        return {
            "answer": "Refunds take 5 to 7 working days.",
            "sources": ["refunds"],
            "found": True,
        }

    monkeypatch.setattr(main, "answer", fake_answer)
    response = client.post("/ask", json={"question": "how long do refunds take"})
    assert response.status_code == 200
    body = response.json()
    assert body["found"] is True
    assert body["sources"] == ["refunds"]
    assert "answer" in body


def test_ask_rejects_empty_question(client):
    assert client.post("/ask", json={"question": ""}).status_code == 422
