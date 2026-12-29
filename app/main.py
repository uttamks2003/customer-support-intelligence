import json
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine, get_db
from app.llm_triage import TriageResult, triage_ticket
from app.logging_config import configure_logging
from app.models import TicketModel
from app.rag import answer, build_index, load_documents
from app.schemas import Category, Ticket

DATA_PATH = Path("data_sample/tickets.json")
configure_logging()
logger = logging.getLogger(__name__)

DbSession = Annotated[Session, Depends(get_db)]


class TriageRequest(BaseModel):
    text: str = Field(..., min_length=1)


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1)


def to_model(ticket: Ticket) -> TicketModel:
    """Pydantic -> SQLAlchemy. Enums become strings; dates stay date objects."""
    return TicketModel(
        ticket_id=ticket.ticket_id,
        customer_name=ticket.customer_name,
        subject=ticket.subject,
        message=ticket.message,
        category=ticket.category.value,
        status=ticket.status,
        priority=ticket.priority,
        created_at=ticket.created_at,
    )


def to_schema(row: TicketModel) -> Ticket:
    """SQLAlchemy -> Pydantic. Pydantic converts strings back to enums and dates."""
    return Ticket.model_validate(row, from_attributes=True)


def seed_if_empty() -> None:
    """Load valid sample tickets only when the table is empty."""
    db = SessionLocal()
    try:
        if db.query(TicketModel).count() == 0:
            records = json.loads(DATA_PATH.read_text(encoding="utf-8"))
            for record in records:
                try:
                    ticket = Ticket(**record)
                except ValidationError:
                    continue  # skips T009
                db.add(to_model(ticket))
            db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)
    seed_if_empty()
    # Build the knowledge-base index once. Loading the embedding model is slow,
    # so it must not happen per request.
    app.state.rag_index = build_index(load_documents())
    yield


app = FastAPI(title="Customer Support Intelligence API", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/tickets", response_model=list[Ticket])
def list_tickets(
    db: DbSession,
    status: Literal["open", "pending", "closed"] | None = None,
    category: Category | None = None,
    priority: Literal["low", "medium", "high"] | None = None,
) -> list[Ticket]:
    query = db.query(TicketModel)
    if status:
        query = query.filter(TicketModel.status == status)
    if category:
        query = query.filter(TicketModel.category == category.value)
    if priority:
        query = query.filter(TicketModel.priority == priority)
    rows = query.order_by(TicketModel.ticket_id).all()
    return [to_schema(row) for row in rows]


@app.get("/tickets/{ticket_id}", response_model=Ticket)
def get_ticket(ticket_id: str, db: DbSession) -> Ticket:
    row = db.get(TicketModel, ticket_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return to_schema(row)


@app.post("/tickets", response_model=Ticket, status_code=201)
def create_ticket(ticket: Ticket, db: DbSession) -> Ticket:
    if db.get(TicketModel, ticket.ticket_id) is not None:
        raise HTTPException(status_code=409, detail="Ticket already exists")
    try:
        db.add(to_model(ticket))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Ticket already exists")
    return ticket


@app.patch("/tickets/{ticket_id}", response_model=Ticket)
def update_ticket(ticket_id: str, updates: dict, db: DbSession) -> Ticket:
    row = db.get(TicketModel, ticket_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    allowed = set(Ticket.model_fields) - {"ticket_id"}
    unknown = set(updates) - allowed
    if unknown:
        raise HTTPException(status_code=422, detail=f"Unknown fields: {sorted(unknown)}")

    merged = {**to_schema(row).model_dump(), **updates}
    try:
        updated = Ticket(**merged)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors())

    row.customer_name = updated.customer_name
    row.subject = updated.subject
    row.message = updated.message
    row.category = updated.category.value
    row.status = updated.status
    row.priority = updated.priority
    row.created_at = updated.created_at
    db.commit()
    db.refresh(row)
    return to_schema(row)


@app.post("/triage", response_model=TriageResult)
def triage(body: TriageRequest) -> TriageResult:
    result = triage_ticket(body.text)
    logger.info("triage source=%s category=%s", result.source, result.category.value)
    return result

@app.post("/ask")
def ask(body: AskRequest, request: Request) -> dict:
    index = request.app.state.rag_index
    result = answer(body.question, index)
    logger.info(
        "ask found=%s sources=%s question=%r",
        result["found"],
        result["sources"],
        body.question,
    )
    return result