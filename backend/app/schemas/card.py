
from pydantic import BaseModel, ConfigDict, Field


class CardCreate(BaseModel):
    card_uid: str = Field(min_length=1, max_length=50)
    student_id: int = Field(gt=0)


class CardResponse(BaseModel):
    id: int
    card_uid: str
    student_id: int | None = None

    model_config = ConfigDict(from_attributes=True)
