from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


DATABASE_URL = "sqlite:///./habit_tracker.db"


#it is the interface sql alchemy uses to communicate with the database
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  
)

#all our models- user,habit,habitlog; inherit from this base class
class Base(DeclarativeBase):
    pass


#every apirequest gets its session rather than sharing one global session
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


def get_db() -> Generator[Session, None, None]:
    #create a new dbase session
    db = SessionLocal()
    try:
        #give session to the api endpoint
        yield db

    finally:
        db.close()