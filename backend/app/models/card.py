
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class Card(Base):
    __tablename__ = "cards"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    card_uid: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    student_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("students.id"),
        unique=True,
        nullable=True
    )
