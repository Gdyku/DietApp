import enum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

if TYPE_CHECKING:
    from app.models.recipe import Recipe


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
            native_enum=False,
            length=30,
            create_constraint=True,
            name="ck_meal_types_code",
            values_callable=lambda e: [m.value for m in e],
        ),
        unique=True,
    )
    sort_order: Mapped[int] = mapped_column(unique=True)
    recipes: Mapped[list["Recipe"]] = relationship(
        secondary="recipe_meal_types", back_populates="meal_types"
    )


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(50), unique=True)
