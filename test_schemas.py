from app.schemas import HabitCreate, HabitUpdate, HabitLogCreate

habit = HabitCreate(
    name="Coding",
    description="Practice DSA"
)
print(habit.model_dump())


habit_without_description = HabitCreate(
    name="Reading"
)
print(habit_without_description.model_dump())



update = HabitUpdate(name="Python")
print(update.model_dump(exclude_unset=True))



log = HabitLogCreate(completed=True)
print(log.model_dump())



try:
    invalid_habit = HabitCreate(name="")
except Exception as error:
    print("Validation failed!")
    print(error)
