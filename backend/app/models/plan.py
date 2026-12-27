import datetime as dt
import uuid
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.meal import MealType
from app.models.recipe import Recipe


class MealPlan(Base):
    __tablename__ = "meal_plans"
    __table_args__ = (UniqueConstraint("user_id", "date", name="uq_meal_plans_user_id_date"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    date: Mapped[dt.date] = mapped_column(Date)
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    items: Mapped[list["MealPlanItem"]] = relationship(
        back_populates="plan",
        cascade="all, delete-orphan",
        order_by="MealPlanItem.id",
    )


class MealPlanItem(Base):
    __tablename__ = "meal_plan_items"
    __table_args__ = (
        UniqueConstraint("plan_id", "meal_type_id", name="uq_meal_plan_items_plan_id_meal_type_id"),
        CheckConstraint("portion > 0", name="ck_meal_plan_items_portion_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    plan_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("meal_plans.id", ondelete="CASCADE"))
    meal_type_id: Mapped[int] = mapped_column(ForeignKey("meal_types.id", ondelete="RESTRICT"))
    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipes.id", ondelete="RESTRICT"))
    portion: Mapped[Decimal] = mapped_column(Numeric(3, 2))
    # Makro całej pozycji po przeskalowaniu, zapisane w chwili generowania jadłospisu.
    kcal: Mapped[Decimal] = mapped_column(Numeric(7, 2))
    protein_g: Mapped[Decimal] = mapped_column(Numeric(7, 2))
    fat_g: Mapped[Decimal] = mapped_column(Numeric(7, 2))
    carbs_g: Mapped[Decimal] = mapped_column(Numeric(7, 2))
    plan: Mapped[MealPlan] = relationship(back_populates="items")
    meal_type: Mapped[MealType] = relationship()
    recipe: Mapped[Recipe] = relationship()
