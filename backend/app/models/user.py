import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    email: Mapped[str | None] = mapped_column(String(255), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    goals: Mapped[list["UserGoal"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="UserGoal.valid_from",
    )


class UserGoal(Base):
    __tablename__ = "user_goals"
    __table_args__ = (
        UniqueConstraint("user_id", "valid_from", name="uq_user_goals_user_id_valid_from"),
        CheckConstraint(
            "kcal > 0 AND protein_g >= 0 AND fat_g >= 0 AND carbs_g >= 0",
            name="ck_user_goals_values_positive",
        ),
        CheckConstraint(
            "meals_per_day BETWEEN 1 AND 5",
            name="ck_user_goals_meals_per_day_range",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    # Daily goals.
    kcal: Mapped[int]
    protein_g: Mapped[Decimal] = mapped_column(Numeric(6, 1))
    fat_g: Mapped[Decimal] = mapped_column(Numeric(6, 1))
    carbs_g: Mapped[Decimal] = mapped_column(Numeric(6, 1))
    meals_per_day: Mapped[int] = mapped_column(default=5)

    # from when the goal is valid; the current one is the one with the latest date <= today..
    valid_from: Mapped[date] = mapped_column(Date, server_default=func.current_date())

    user: Mapped[User] = relationship(back_populates="goals")
