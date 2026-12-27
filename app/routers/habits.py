from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Habit, HabitLog, User
from app.schemas import HabitCreate, HabitUpdate, HabitResponse, HabitDetailResponse
from app.auth import get_current_user

from datetime import date

router = APIRouter(prefix="/habits",tags=["Habits"])


#create habit
@router.post(
    "",
    response_model=HabitResponse,
    status_code=status.HTTP_201_CREATED
)
def create_habit(
    habit_data: HabitCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    #check if user exists
    user = db.get(User, current_user.id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )


    habit_values = habit_data.model_dump()
    new_habit = Habit(**habit_values,user_id=current_user.id)

    db.add(new_habit)
    db.commit()
    db.refresh(new_habit)

    return new_habit




#get all habits of a user
@router.get("",response_model=list[HabitResponse])
def get_habits(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    statement = select(Habit).where(
        Habit.user_id == current_user.id
    )

    habits = db.scalars(statement).all()
    return habits




#get a single habit and its info about chekins
@router.get("/{habit_id}", response_model=HabitDetailResponse)
def get_habit(
    habit_id: int,
    current_user: User = Depends(get_current_user),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=10),
    db: Session = Depends(get_db)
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

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after End date"
        )

    log_statement = select(HabitLog).where(
        HabitLog.habit_id == habit_id
    )

    if start_date:
        log_statement = log_statement.where(
            HabitLog.log_date >= start_date
        )

    if end_date:
        log_statement = log_statement.where(
            HabitLog.log_date <= end_date
        )

    #sort the logs by date and then show 10 of them 
    log_statement = (
        log_statement
        .order_by(HabitLog.log_date.desc())
        .offset(skip)
        .limit(limit)
    )

    check_ins = db.scalars(log_statement).all()

    return {
        **HabitResponse.model_validate(habit).model_dump(),
        "check_ins": check_ins
    }




#update a habit
@router.patch(
    "/{habit_id}",
    response_model=HabitResponse
)
def update_habit(
    habit_id: int,
    habit_data: HabitUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    statement = select(Habit).where(
        Habit.id == habit_id,
        Habit.user_id == current_user.id
    )

    habit = db.scalar(statement)

    if habit is None:
        raise HTTPException(
            status_code=404,
            detail="Habit not found"
        )

    update_data = habit_data.model_dump(exclude_unset=True)

    if "name" in update_data and update_data["name"] is None:
        raise HTTPException(
            status_code=422,
            detail="Habit name cannot be null"
        )

    if "is_active" in update_data and update_data["is_active"] is None:
        raise HTTPException(
            status_code=422,
            detail="Activity status cannot be null"
        )


    for field, value in update_data.items():
        setattr(habit, field, value)

    db.commit()
    db.refresh(habit)

    return habit






#delete a habit and its data
@router.delete("/{habit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_habit(habit_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):

    statement = select(Habit).where(
        Habit.id == habit_id,
        Habit.user_id == current_user.id
    )

    habit = db.scalar(statement)

    if habit is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habit not found"
        )

    db.delete(habit)
    db.commit()
    return None
