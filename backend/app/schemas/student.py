
from pydantic import BaseModel, ConfigDict, Field


class StudentCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    classroom: str = Field(min_length=1, max_length=20)


class StudentResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    classroom: str

    model_config = ConfigDict(from_attributes=True)
