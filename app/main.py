from fastapi import FastAPI

app = FastAPI(
    title = "Habit Tracker API",
    description = "Track daily habits and monitor progress",
    version = "1.0.0"
)

@app.get("/")
def func():
    return {
        "message": "Welcome to the Habit Tracker!"
    }

