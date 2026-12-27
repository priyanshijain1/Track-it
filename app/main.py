from fastapi import FastAPI
from app.routers import auth, check_ins, dashboard, habits

app = FastAPI(
    title = "Habit Tracker API",
    description = "Track daily habits and monitor progress",
    version = "1.0.0"
)

app.include_router(auth.router)
app.include_router(habits.router)
app.include_router(check_ins.router)
app.include_router(dashboard.router)

@app.get("/")
def root():
    return {
        "message": "Welcome to the Habit Tracker!"
    }

