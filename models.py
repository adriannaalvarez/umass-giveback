from datetime import datetime
from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel


class UserEventLink(SQLModel, table=True):
    user_id: int = Field(foreign_key="user.id", primary_key=True)
    event_id: int = Field(foreign_key="event.id", primary_key=True)


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str = Field(..., unique=True)
    password: str
    role: str

    hosted_events: List["Event"] = Relationship(back_populates="club")

    attending_events: List["Event"] = Relationship(
        back_populates="attendees",
        link_model=UserEventLink
    )


class Event(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = Field(None, max_length=500)
    hours: int = Field(..., ge=1, le=12)
    location: Optional[str] = Field(None, max_length=500)
    date: datetime

    club_id: Optional[int] = Field(default=None, foreign_key="user.id")
    club: Optional[User] = Relationship(back_populates="hosted_events")

    attendees: List[User] = Relationship(
        back_populates="attending_events",
        link_model=UserEventLink
    )
