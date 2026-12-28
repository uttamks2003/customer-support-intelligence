import json
import logging
from collections.abc import Callable
from functools import lru_cache
from pathlib import Path
from typing import Literal

import httpx
import joblib
from pydantic import BaseModel, Field, ValidationError

from app.schemas import Category

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"
MODEL_PATH = Path("models/ticket_classifier.joblib")
TIMEOUT_SECONDS = 20.0

FALLBACK_REPLY = (
    "Thank you for contacting us. A support agent will review your ticket "
    "and reply shortly."
)

logger = logging.getLogger(__name__)


class TriageFields(BaseModel):
    """What the LLM must return. Validated strictly, because LLM output is untrusted."""

    category: Category
    sentiment: Literal["positive", "neutral", "negative"]
    priority: Literal["low", "medium", "high"]
    draft_reply: str = Field(..., min_length=1)


class TriageResult(TriageFields):
    source: Literal["llm", "fallback"]


def build_prompt(text: str) -> str:
    return (
        "You triage customer support tickets. Respond with JSON only, no other text.\n"
        '"category" must be one of: billing, account, shipping, product, technical, promotions.\n'
        '"sentiment" must be one of: positive, neutral, negative.\n'
        '"priority" must be one of: low, medium, high.\n'
        '"draft_reply" is a short, polite reply to the customer (one or two sentences).\n\n'
        f"Ticket:\n{text}"
    )


def call_llm(prompt: str) -> str:
    response = httpx.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
        },
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()["response"]


@lru_cache(maxsize=1)
def load_classifier():
    """Load the Day 6 classifier once. Requires train_classifier.py to have run."""
    return joblib.load(MODEL_PATH)


def fallback_triage(text: str) -> TriageResult:
    """Rule-free path: the Day 6 classifier picks the category, fixed values for the rest."""
    category = str(load_classifier().predict([text])[0])
    return TriageResult(
        category=category,
        sentiment="neutral",
        priority="medium",
        draft_reply=FALLBACK_REPLY,
        source="fallback",
    )


LLMFunc = Callable[[str], str]


def triage_ticket(text: str, llm: LLMFunc = call_llm) -> TriageResult:
    """Ask the LLM for triage. On any failure, return the fallback result instead."""
    try:
        raw = llm(build_prompt(text))
        fields = TriageFields.model_validate(json.loads(raw))
        return TriageResult(**fields.model_dump(), source="llm")
    except (
        httpx.TimeoutException,
        httpx.ConnectError,
        httpx.HTTPStatusError,
        json.JSONDecodeError,
        ValidationError,
    ) as exc:
        logger.warning("LLM triage failed, using fallback: %s", type(exc).__name__)
        return fallback_triage(text)