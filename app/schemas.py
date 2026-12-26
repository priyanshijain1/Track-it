from datetime import date
from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    model_config = ConfigDict(from_attributes=True)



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
