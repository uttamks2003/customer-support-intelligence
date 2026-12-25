from sqlalchemy import Column, Date, String

from app.database import Base


class TicketModel(Base):
    __tablename__ = "tickets"

    ticket_id = Column(String, primary_key=True, index=True)
    customer_name = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    message = Column(String, nullable=False)
    category = Column(String, nullable=False, index=True)
    status = Column(String, nullable=False, index=True)
    priority = Column(String, nullable=False)
    created_at = Column(Date, nullable=False)