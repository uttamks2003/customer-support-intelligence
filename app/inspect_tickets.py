import json
from pathlib import Path


def load_tickets(file_path: Path) -> list[dict]:
  """Read and parse the JSON ticket file into a Python list of dicts."""
  with open(file_path, "r", encoding="utf-8") as f:
    return json.load(f)


def summarize_tickets(tickets: list[dict]) -> None:
  """Print basic summary stats and flag any empty ticket messages."""
  status_counts: dict[str, int] = {}
  empty_messages: list[str] = []

  for ticket in tickets:
    status = ticket["status"]
    status_counts[status] = status_counts.get(status, 0) + 1

    if not ticket["message"].strip():
      empty_messages.append(ticket["ticket_id"])

  print(f"Total tickets: {len(tickets)}")
  print(f"Status counts: {status_counts}")
  print(f"Tickets with empty messages: {empty_messages}")
  print("\nAll tickets:")
  for ticket in tickets:
    print(f"  - {ticket['ticket_id']}: {ticket['subject']}")


if __name__ == "__main__":
  data_path = Path("data_sample/tickets.json")
  tickets = load_tickets(data_path)
  summarize_tickets(tickets)