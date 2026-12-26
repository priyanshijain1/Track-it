from datetime import date

from sqlalchemy import (
    Boolean,
    Date,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True
    )
    password_hash: Mapped[str] = mapped_column(String(255))
    habits: Mapped[list["Habit"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )


class Habit(Base):
    __tablename__ = "habits"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(Text)
    start_date: Mapped[date] = mapped_column(
        Date,
        default=date.today
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )
    user: Mapped["User"] = relationship(
        back_populates="habits"
    )
    logs: Mapped[list["HabitLog"]] = relationship(
        back_populates="habit",
        cascade="all, delete-orphan"
    )



class HabitLog(Base):
    __tablename__ = "habit_logs"
    #no two records for the same habit on the same date.
    __table_args__ = (
        UniqueConstraint(
            "habit_id",
            "log_date",
            name="uq_habit_log_date"
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    habit_id: Mapped[int] = mapped_column(
        ForeignKey("habits.id")
    )
    log_date: Mapped[date] = mapped_column(
        Date,
        default=date.today
    )
    completed: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )
    habit: Mapped["Habit"] = relationship(
        back_populates="logs"
    )
