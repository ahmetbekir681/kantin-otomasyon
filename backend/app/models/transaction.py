
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    ForeignKey,
    Numeric,
    String,
    DateTime,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    idempotency_key: Mapped[str | None] = mapped_column(
        String(36),
        unique=True,
        nullable=True
    )

    account_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("accounts.id"),
        nullable=False
    )

    transaction_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # IADE BILGILERI
    reversed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    reversed_by_user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    reversal_reason: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
