from datetime import date
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class HabitCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(
        default=None,
        max_length=500
    )


class HabitUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )
    description: str | None = Field(
        default=None,
        max_length=500
    )
    is_active: bool | None = None


class HabitResponse(BaseModel):
    id: int
    user_id: int
    name: str
    description: str | None
    start_date: date
    is_active: bool


    model_config = ConfigDict(from_attributes=True)



class HabitLogCreate(BaseModel):
    log_date: date = Field(default_factory=date.today)
    completed: bool = True


class HabitLogResponse(BaseModel):
    id: int
    habit_id: int
    log_date: date
    completed: bool
    model_config = ConfigDict(from_attributes=True)


class HabitDetailResponse(HabitResponse):
    check_ins: list[HabitLogResponse] = Field(default_factory=list)



class HabitProgress(BaseModel):
    habit_id: int
    name: str
    is_active: bool
    current_streak: int
    best_streak: int
    completion_rate: float = Field(ge=0, le=100)
    completed_days: int
    elapsed_days: int


class DashboardResponse(BaseModel):
    user_id: int
    total_habits: int
    active_habits: int
    total_completed_checkins: int
    habits: list[HabitProgress]