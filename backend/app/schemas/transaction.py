
from decimal import Decimal
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class DepositRequest(BaseModel):
    student_id: int = Field(gt=0)

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    description: str | None = Field(
        default="Veli nakit para yüklemesi",
        max_length=255
    )


class PurchaseRequest(BaseModel):
    card_uid: str = Field(
        min_length=1,
        max_length=50
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    description: str | None = Field(
        default="Kantin alışverişi",
        max_length=255
    )

    idempotency_key: str = Field(
        min_length=36,
        max_length=36
    )


class TransactionResponse(BaseModel):
    id: int
    account_id: int
    transaction_type: str
    amount: Decimal
    description: str | None
    created_at: datetime

    student_name: str | None = None

    # IADE BILGILERI
    reversed_at: datetime | None = None
    reversed_by_user_id: int | None = None
    reversal_reason: str | None = None

    model_config = ConfigDict(from_attributes=True)


class TransactionReverseRequest(BaseModel):
    reason: str = Field(
        min_length=3,
        max_length=255
    )
