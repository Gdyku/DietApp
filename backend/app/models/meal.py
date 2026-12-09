import enum 

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Enum, String

from app.db import Base

class MealTypeCode(enum.StrEnum):
    BREAKFAST = "breakfast"
    SECOND_BREAKFAST = "second_breakfast"
    LUNCH = "lunch"
    SNACK = "snack"
    DINNER = "dinner"

class MealType(Base):
    __tablename__ = "meal_types"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[MealTypeCode] = mapped_column(
        Enum(
            MealTypeCode,
            narive_enum=False,
            length=30,
            create_constraint=True,
            values_callable=lambda e: [m.value for m in e],
        ),
        unique=True,
    )
    sort_order: Mapped[int] = mapped_column(unique=True)

class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(50), unique=True)
