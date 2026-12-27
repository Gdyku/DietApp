import enum

from decimal import Decimal
from sqlalchemy import Numeric, UniqueConstraint, String, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

class IngredientSource(enum.StrEnum):
    CIQUAL = "ciqual"
    USDA = "usda"
    MANUAL = "manual"

class Ingredient(Base):
    __tablename__ = "ingredients"
    __table_args__ = (UniqueConstraint("source", "source_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True)
    source: Mapped[IngredientSource] = mapped_column(
        Enum(
            IngredientSource,
            native_enum=False,
            length=20,
            create_constraint=True,
            name="ck_ingredients_source",
            values_callable=lambda e: [m.value for m in e],
        )
    )
    source_id: Mapped[str | None] = mapped_column(String(50))
    source_name: Mapped[str | None] = mapped_column(String(255))
    #Nutritional values ​​per 100 g of product.
    kcal: Mapped[Decimal] = mapped_column(Numeric(7, 2))
    protein_g: Mapped[Decimal] = mapped_column(Numeric(7, 2))
    fat_g: Mapped[Decimal] = mapped_column(Numeric(7, 2))
    carbs_g: Mapped[Decimal] = mapped_column(Numeric(7, 2))
    fiber_g: Mapped[Decimal | None] = mapped_column(Numeric(7, 2))
    translations: Mapped[list["IngredientTranslation"]] = relationship(
        back_populates="ingredient", cascade="all , delete-orphan"
    )

class IngredientTranslation(Base):
    __tablename__ = "ingredient_translations"

    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id", ondelete="CASCADE"),
        primary_key = True
    )
    locale: Mapped[str] = mapped_column(String(5), primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    ingredient: Mapped[Ingredient] = relationship(back_populates="translations")