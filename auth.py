import secrets

from database import get_session
from fastapi import Depends, Request
from itsdangerous import URLSafeTimedSerializer
from models import User
from sqlmodel import Session, select

# Secret key for signing session cookies
SECRET_KEY = secrets.token_hex(32)
serializer = URLSafeTimedSerializer(SECRET_KEY)


def create_session_token(username: str) -> str:
    return serializer.dumps(username)


def verify_session_token(token: str) -> str | None:
    try:  # Token expires after 1 hour (3600 seconds)
        username = serializer.loads(token, max_age=3600)
        return username
    except:
        return None


def get_user_by_email(session, email: str):
    return session.exec(
        select(User).where(User.email == email)
    ).first()


def get_current_user(request: Request, session: Session = Depends(get_session)):
    """Get the currently logged-in user from the session cookie"""
    token = request.cookies.get("session")
    if not token:
        return None

    email = verify_session_token(token)
    if not email:
        return None

    # Fetch user from DB
    user = session.exec(
        select(User).where(User.email == email)
    ).first()

    return user
