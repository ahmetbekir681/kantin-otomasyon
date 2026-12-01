
from pydantic import BaseModel, ConfigDict, Field


class StudentCreate(BaseModel):
    student_number: str = Field(min_length=1, max_length=20)
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    classroom: str = Field(min_length=1, max_length=20)


class StudentResponse(BaseModel):
    id: int
    student_number: str
    first_name: str
    last_name: str
    classroom: str

    model_config = ConfigDict(from_attributes=True)
