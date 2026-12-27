from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from datetime import date, timedelta

from app.database import get_db
from app.models import Habit, HabitLog, User
from app.schemas import DashboardResponse, HabitProgress
from app.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def calculate_best_streak(completed_dates: set[date]) -> int:
    if not completed_dates:
        return 0

    sorted_dates = sorted(completed_dates)

    best_streak = 1
    current_streak = 1

    for index in range(1, len(sorted_dates)):
        previous_date = sorted_dates[index - 1]
        current_date = sorted_dates[index]

        if current_date == previous_date + timedelta(days=1):
            current_streak += 1
        else:
            current_streak = 1

        best_streak = max(best_streak, current_streak)

    return best_streak



def calculate_current_streak(completed_dates: set[date]) -> int:
    if not completed_dates:
        return 0

    today = date.today()

    #if today is not in completed,check for yesterday,if not then streak is 0
    current_date = (
        today if today in completed_dates
        else today - timedelta(days=1)
    )

    current_streak = 0

    while current_date in completed_dates:
        current_streak += 1
        current_date -= timedelta(days=1)

    return current_streak





@router.get("/progress", response_model=DashboardResponse)
def get_dashboard_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    
    user = db.get(User, current_user.id)
    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    habits = db.scalars(
        select(Habit).where(Habit.user_id == current_user.id)
    ).all()

    
    log_statement = (
        select(HabitLog.habit_id, HabitLog.log_date)
        .join(Habit, Habit.id == HabitLog.habit_id)
        .where(
            Habit.user_id == current_user.id,
            HabitLog.completed.is_(True)
        )
    )

    completed_logs = db.execute(log_statement).all()

    completed_dates_by_habit: dict[int, set[date]] = {}

    for habit_id, log_date in completed_logs:
        completed_dates_by_habit.setdefault(
            habit_id, set()
        ).add(log_date)

    today = date.today()

    habit_progress = []

    #calculate for each habit
    for habit in habits:
        completed_dates = completed_dates_by_habit.get(habit.id, set())
        elapsed_days = max((today - habit.start_date).days + 1, 0)
        completed_days = len(completed_dates)

        if elapsed_days > 0:
            completion_rate = (completed_days / elapsed_days) * 100
        else:
            completion_rate = 0.0

        current_streak = calculate_current_streak(completed_dates)
        best_streak = calculate_best_streak(completed_dates)

        habit_progress.append(
            HabitProgress(
                habit_id=habit.id,
                name=habit.name,
                is_active=habit.is_active,
                current_streak=current_streak,
                best_streak=best_streak,
                completion_rate=round(completion_rate, 2),
                completed_days=completed_days,
                elapsed_days=elapsed_days
            )
        )

    return DashboardResponse(
        user_id=current_user.id,
        total_habits=len(habits),
        active_habits=sum(
            1 for habit in habits if habit.is_active
        ),
        total_completed_checkins=len(completed_logs),
        habits=habit_progress
    )
