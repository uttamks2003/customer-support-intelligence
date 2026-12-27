import pandas as pd

from app.analysis import clean_tickets


def make_raw(**overrides) -> pd.DataFrame:
    row = {
        "ticket_id": ["T1"],
        "customer_name": [" Asha "],
        "subject": ["Refund"],
        "message": [None],
        "category": ["Billing"],
        "status": ["OPEN"],
        "priority": ["High"],
        "created_at": ["2026-11-01"],
    }
    row.update(overrides)
    return pd.DataFrame(row)


def test_missing_message_becomes_empty_and_flagged():
    clean = clean_tickets(make_raw())
    assert clean.loc[0, "message"] == ""
    assert not clean.loc[0, "has_message"]


def test_text_is_normalised():
    clean = clean_tickets(make_raw())
    assert clean.loc[0, "customer_name"] == "Asha"
    assert clean.loc[0, "category"] == "billing"
    assert clean.loc[0, "status"] == "open"
    assert clean.loc[0, "priority"] == "high"


def test_invalid_date_becomes_nat():
    clean = clean_tickets(make_raw(created_at=["not-a-date"]))
    assert pd.isna(clean.loc[0, "created_at"])


def test_duplicate_ticket_ids_are_removed():
    raw = pd.concat([make_raw(), make_raw()], ignore_index=True)
    assert len(clean_tickets(raw)) == 1