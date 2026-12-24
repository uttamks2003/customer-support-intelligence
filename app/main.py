import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import ValidationError

from app.schemas import Ticket

DATA_PATH = Path("data_sample/tickets.json")

app = FastAPI(title="Customer Support Intelligence API")

def load_seed_tickets() -> dict[str, Ticket]:
    #Load valid sample tickets. Invalid records (e.g. T009) are skipped.
    seeded: dict[str, Ticket] = {}
    records = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    for record in records:
        try:
            ticket = Ticket(**record)
        except ValidationError:
            continue
        seeded[ticket.ticket_id] = ticket
    return seeded

tickets_db: dict[str, Ticket] = load_seed_tickets()

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/tickets", response_model=list[Ticket])
def list_tickets() -> list[Ticket]:
    return list(tickets_db.values())

@app.get("/tickets/{ticket_id}", response_model=Ticket)
def get_ticket(ticket_id: str) -> Ticket:
    ticket = tickets_db.get(ticket_id)
    if ticket is None:
        raise HTTPException(status_code =404, detail="Ticket not found")
    return ticket

@app.post("/tickets", response_model=Ticket, status_code=201)
def create_ticket(ticket: Ticket) -> Ticket:
    if ticket.ticket_id in tickets_db:
        raise HTTPException(status_code=409, detail="Ticket already exists")
    tickets_db[ticket.ticket_id] = ticket
    return ticket

@app.patch("/tickets/{ticket_id}", response_model=Ticket)
def update_ticket(ticket_id: str, updates: dict) -> Ticket:
    ticket = tickets_db.get(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    # Only allow updates to fields that exist on the model
    allowed = set(Ticket.model_fields) - {"ticket_id"}
    unknown = set(updates) - allowed
    if unknown:
        raise HTTPException(status_code=422, detail=f"Unknown fields: {sorted(unknown)}")

    # Re-validate the full record so PATCH can't bypass schema rules
    merged = {**ticket.model_dump(), **updates}
    try:
        updated = Ticket(**merged)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors())

    tickets_db[ticket_id] = updated
    return updated