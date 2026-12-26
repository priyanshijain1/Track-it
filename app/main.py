from fastapi import FastAPI
from app.routers import habits

app = FastAPI(
    title = "Habit Tracker API",
    description = "Track daily habits and monitor progress",
    version = "1.0.0"
)

app.include_router(habits.router)

@app.get("/")
def func():
    return {
        "message": "Welcome to the Habit Tracker!"
    }

