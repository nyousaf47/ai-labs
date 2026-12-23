"""T00 data models: Pydantic checks data when an object is created."""

from pydantic import BaseModel, Field


# --- Product ---
# The model fetch.py uses. Field(gt=0) adds a rule: price must be greater than 0.
class Product(BaseModel):
    """A product from the shop API."""

    name: str
    price: float = Field(gt=0)
    in_stock: bool


# --- Practice: support models ---
# Fields with a default value are optional when creating the object.
class Customer(BaseModel):
    """A customer who contacts support."""

    name: str
    email: str
    is_vip: bool = False


class SupportTicket(BaseModel):
    """A message a customer sends to support."""

    id: int = Field(gt=0)
    subject: str
    message: str
    priority: int = 1


# --- Practice: inheritance ---
# UrgentTicket extends SupportTicket: it gets all 4 fields and adds 1.
class UrgentTicket(SupportTicket):
    """A ticket that is passed to a person."""

    escalated_to: str
