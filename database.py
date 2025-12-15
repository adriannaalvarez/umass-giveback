import os
from datetime import datetime

from models import Event, User
from sqlmodel import Session, SQLModel, create_engine, select

# Simple in-memory user database
# In production, this would be a real database
DATABASE_URL = os.getenv(
    "DATABASE_URL", "sqlite:///./database.db"
)
engine = create_engine(DATABASE_URL, echo=False)


def get_session():
    with Session(engine) as session:
        yield session


def seed_data():
    with Session(engine) as session:
        existing_users = session.exec(select(User)).first()
        if existing_users:
            return

        student = User(
            name="Student Example",
            email="student@example.com",
            password="fakepassword",
            role="student",
        )
        club = User(
            name="Club Example",
            email="club@example.com",
            password="fakepassword",
            role="club",
        )

        session.add_all([student, club])
        session.commit()

        event1 = Event(
            name="Blood Drive",
            description="Help with the setup of the local blood drive!",
            hours=6,
            location="University Health Services",
            club_id=club.id,
            date=datetime(2025, 12, 18, 9, 0)  # type: ignore
        )

        event2 = Event(
            name="Soup Kitchen",
            description="Serve hot meals at the soup kitchen",
            hours=2,
            location="Not Bread Alone Soup Kitchen",
            club_id=club.id,
            date=datetime(2025, 12, 20, 14, 0)  # type: ignore
        )

        session.add_all([event1, event2])
        session.commit()
