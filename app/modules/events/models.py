from datetime import UTC, datetime
from enum import StrEnum

from sqlmodel import Field, SQLModel


class EventType(StrEnum):
    ORDER_COMPLETED = "order.completed"
    ORDER_CANCELLED = "order.cancelled"
    PAYMENT_RECEIVED = "payment.received"
    PAYMENT_FAILED = "payment.failed"
    USER_REGISTERED = "user.registered"
    USER_LOGIN = "user.login"
    PASSWORD_RESET = "password.reset"
    TICKET_CREATED = "ticket.created"
    TICKET_UPDATED = "ticket.updated"
    SYSTEM_MAINTENANCE = "system.maintenance"  



class Event(SQLModel, table=True):
    __tablename__ = "events" # type: ignore

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    description: str | None = Field(default=None, max_length=1000)

    event_type: EventType = Field(index=True)

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))