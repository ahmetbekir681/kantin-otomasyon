
from decimal import Decimal

from pydantic import BaseModel, Field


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
