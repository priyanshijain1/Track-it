from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def func():
    return "Welcome to the Habit Tracker!"

