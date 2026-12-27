from decimal import Decimal
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, CheckConstraint, Numeric, ForeignKey, Text, Column, Table
from sqlalchemy.dialects.postgresql import JSONB

from app.db import Base
from app.models.ingredient import Ingredient
from app.models.meal import MealType, Tag

recipe_meal_types = Table(
    "recipe_meal_types",
    Base.metadata,
    Column("recipe_id", ForeignKey("recipes.id", ondelete="CASCADE"), primary_key=True),
    Column("meal_type_id", ForeignKey("meal_types.id", ondelete="CASCADE"), primary_key=True),
)

recipe_tags = Table(
    "recipe_tags",
    Base.metadata,
    Column("recipe_id", ForeignKey("recipes.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

class Recipe(Base):
    __tablename__ = "recipes"
    __table_args__ = (
        CheckConstraint("servings > 0",
        name="ck_recipes_servings_positive"
        ),
        CheckConstraint(
            "min_portion > 0 AND min_portion <= max_portion",
            name="ck_recipes_portion_range"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True)
    servings: Mapped[int] = mapped_column(default=1)
    prep_minutes: Mapped[int | None]
    #The limits for the portion multiplier within which the generator can scale a recipe.
    min_portion: Mapped[Decimal] = mapped_column(Numeric(3, 2), default=Decimal("0.70"))
    max_portion: Mapped[Decimal] = mapped_column(Numeric(3, 2), default=Decimal("1.50"))
    source: Mapped[str | None] = mapped_column(String(200))
    verified: Mapped[bool] = mapped_column(default=False)
    translations: Mapped[list["RecipeTranslation"]] = relationship(
        back_populates="recipe", cascade="all, delete-orphan"
    )
    ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="RecipeIngredient.position",
    )
    meal_types: Mapped[list[MealType]] = relationship(secondary=recipe_meal_types)
    tags: Mapped[list[Tag]] = relationship(secondary=recipe_tags)
    meal_types: Mapped[list[MealType]] = relationship(
        secondary=recipe_meal_types,
        back_populates="recipes"
    )
    MealType.recipes = relationship(
        "Recipe",
        secondary=recipe_meal_types,
        back_populates="meal_types"
    )


class RecipeTranslation(Base):
    __tablename__ = "recipe_translations"

    recipe_id: Mapped[str] = mapped_column(
        ForeignKey("recipes.id", ondelete="CASCADE"),
        primary_key=True)
    locale: Mapped[str] = mapped_column(String(5), primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    steps: Mapped[list[str]] = mapped_column(JSONB, default=list)
    recipe: Mapped[Recipe] = relationship(back_populates="translations")

class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"
    __table_args__ = (CheckConstraint("grams > 0", name="ck_recipe_ingredients_grams_positive"),)

    recipe_id: Mapped[int] = mapped_column(
        ForeignKey("recipes.id", ondelete="CASCADE"), primary_key=True
    )
    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id", ondelete="RESTRICT"), primary_key=True
    )
    grams: Mapped[Decimal] = mapped_column(Numeric(7, 1))
    scales_with_portion: Mapped[bool] = mapped_column(default=True)
    position: Mapped[int] = mapped_column(default=0)
    recipe: Mapped[Recipe] = relationship(back_populates="ingredients")
    ingredient: Mapped[Ingredient] = relationship()