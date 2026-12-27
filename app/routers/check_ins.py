from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from datetime import date
from app.auth import get_current_user
from app.database import get_db
from app.models import Habit, HabitLog, User
from app.schemas import HabitLogCreate, HabitLogResponse


router = APIRouter(prefix="/habits", tags=["Habit Check-ins"])



@router.post("/{habit_id}/check-ins", response_model=HabitLogResponse)
def create_check_in(
    habit_id: int,
    log_data: HabitLogCreate,
    response: Response,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    habit = db.scalar(
        select(Habit).where(
            Habit.id == habit_id,
            Habit.user_id == current_user.id
        )
    )

    if habit is None:
        raise HTTPException(
            status_code=404,
            detail="Habit not found"
        )

    #check if the log date is in the future
    if log_data.log_date > date.today():
        raise HTTPException(
            status_code=400,
            detail="Cannot create a check-in for a future date"
        )

    #check if the log date is before the habit start date
    if log_data.log_date < habit.start_date:
        raise HTTPException(
            status_code=400,
            detail="Check-in date cannot be before habit start date"
        )

    #check if it is unique checkin for the habit on the same date
    existing_log = db.scalar(
        select(HabitLog).where(
            HabitLog.habit_id == habit_id,
            HabitLog.log_date == log_data.log_date
        )
    )

    #if exists, we do not create a new log
    if existing_log is not None:
        existing_log.completed = log_data.completed

        db.commit()
        db.refresh(existing_log)

        return existing_log

    #else create a check in
    new_log = HabitLog(
        habit_id=habit_id,
        log_date=log_data.log_date,
        completed=log_data.completed
    )

    db.add(new_log)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A check-in already exists for this date"
        )

    db.refresh(new_log)
    response.status_code = status.HTTP_201_CREATED

    return new_log
