
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    student_number: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False
    )

    first_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    last_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    classroom: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )
