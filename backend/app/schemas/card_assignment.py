
from pydantic import BaseModel, Field


class CardTransferRequest(BaseModel):
    new_student_id: int = Field(gt=0)
