import json

import httpx
import pytest

from app import llm_triage
from app.llm_triage import TriageResult, triage_ticket

TICKET = "I was charged twice for my order"

GOOD_REPLY = json.dumps({
    "category": "billing",
    "sentiment": "negative",
    "priority": "high",
    "draft_reply": "We are sorry about the double charge and are looking into it.",
})


class FakeClassifier:
    def predict(self, texts):
        return ["shipping"] * len(texts)


@pytest.fixture(autouse=True)
def fake_classifier(monkeypatch):
    # Tests never need the real model file
    monkeypatch.setattr(llm_triage, "load_classifier", lambda: FakeClassifier())


def test_valid_llm_response_is_used():
    result = triage_ticket(TICKET, llm=lambda prompt: GOOD_REPLY)
    assert isinstance(result, TriageResult)
    assert result.source == "llm"
    assert result.category == "billing"


def test_invalid_json_falls_back():
    result = triage_ticket(TICKET, llm=lambda prompt: "not json at all")
    assert result.source == "fallback"
    assert result.category == "shipping"
    assert result.priority == "medium"


def test_category_outside_enum_falls_back():
    bad = json.dumps({
        "category": "refunds",
        "sentiment": "negative",
        "priority": "high",
        "draft_reply": "Sorry.",
    })
    assert triage_ticket(TICKET, llm=lambda prompt: bad).source == "fallback"


def test_empty_draft_reply_falls_back():
    bad = json.dumps({
        "category": "billing",
        "sentiment": "neutral",
        "priority": "low",
        "draft_reply": "",
    })
    assert triage_ticket(TICKET, llm=lambda prompt: bad).source == "fallback"


def test_timeout_falls_back():
    def slow(prompt):
        raise httpx.TimeoutException("too slow")

    assert triage_ticket(TICKET, llm=slow).source == "fallback"


def test_connection_error_falls_back():
    def offline(prompt):
        raise httpx.ConnectError("Ollama is not running")

    assert triage_ticket(TICKET, llm=offline).source == "fallback"


def test_fallback_reply_is_never_empty():
    result = triage_ticket(TICKET, llm=lambda prompt: "{}")
    assert result.draft_reply.strip()