import json
from pathlib import Path

from pydantic import ValidationError

from app.schemas import Ticket


def test_sample_tickets() -> None:
    data_path = Path("data_sample/tickets.json")
    with open(data_path, "r", encoding="utf-8") as f:
        raw_tickets = json.load(f)

    valid_count = 0
    invalid_ids = []

    for item in raw_tickets:
        try:
            Ticket(**item)
            valid_count += 1
        except ValidationError as exc:
            invalid_ids.append(item["ticket_id"])
            print(f"[FAILED] {item['ticket_id']}: {exc.errors()[0]['msg']}")

    print(f"Sample tickets passed:{valid_count}, failed:{invalid_ids}")
    assert valid_count == 9, f"Expected 9 valid tickets, got {valid_count}"
    assert invalid_ids ==  ["T009"], f"Expected only T009 to fail, got {invalid_ids}"

def test_invalid_inputs() -> None:
    bad_tickets = [
{
        "ticket_id": "T901",
        "customer_name": "Test User",
        "subject": "Bad priority",
        "message": "This should fail priority validation.",
        "category": "billing",
        "status": "open",
        "priority": "urgent",  # invalid
        "created_at": "2026-11-07",
    },
    {
        "ticket_id": "T902",
        "customer_name": "Test User",
        "subject": "Bad date",
        "message": "This should fail date validation.",
        "category": "shipping",
        "status": "open",
        "priority": "low",
        "created_at": "not-a-date",  # invalid
    },
]

    for bad in bad_tickets:
        try:
            Ticket(**bad)
            raise AssertionError(f"{bad['ticket_id']} should have failed!")
        except ValidationError as exc:
            print(f"[REJECTED OK] {bad['ticket_id']}: {exc.errors()[0]['msg']}")

if __name__ == "__main__":
    test_sample_tickets()
    test_invalid_inputs()
print("All schema tests passed!")