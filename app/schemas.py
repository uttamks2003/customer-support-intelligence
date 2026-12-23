from datetime import date
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Category(str, Enum):
    BILLING = "billing"
    ACCOUNT = "account"
    SHIPPING = "shipping"
    PRODUCT = "product"
    TECHNICAL = "technical"
    PROMOTIONS = "promotions"

class Ticket(BaseModel):
    ticket_id: str
    customer_name: str = Field(..., min_length=1)
    subject: str = Field(..., min_length=3)
    message: str
    category: Category
    status: Literal["open", "pending", "closed"]
    priority: Literal["low", "medium", "high"]
    created_at: date

    @field_validator("message")
    @classmethod
    def message_not_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("message cannot be empty")
        return cleaned