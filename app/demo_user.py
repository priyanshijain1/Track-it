from sqlalchemy import select
from app.database import SessionLocal
from app.models import User


def create_demo_user():
    db = SessionLocal()
    try:
        existing_user = db.scalar(
            select(User).where(User.email == "demo@example.com")
        )

        if existing_user:
            print("Demo user already exists.")
            return

        demo_user = User(
            name="Demo User",
            email="demo@example.com",
            password_hash="demo-value"
        )

        db.add(demo_user)
        db.commit()

        print("Demo user created successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    create_demo_user()
