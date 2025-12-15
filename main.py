import os
import secrets
from contextlib import asynccontextmanager
from datetime import datetime

from auth import create_session_token, get_current_user, verify_session_token
from database import engine, get_session, seed_data
from fastapi import Depends, FastAPI, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from itsdangerous import URLSafeTimedSerializer
from models import Event, User, UserEventLink
from sqlmodel import Session, SQLModel, create_engine, select


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    seed_data()
    yield

app = FastAPI(lifespan=lifespan)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup Jinja2 templates
templates = Jinja2Templates(directory="templates")


@app.post("/login", response_class=HTMLResponse)
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_session)
):
    """Handle login form submission"""

    # Look up the user in the DB
    user = session.exec(
        select(User).where(User.email == email)
    ).first()

    if not user or user.password != password:
        # Login failed
        return """
        <div id="login-error" class="error-message">
            ❌ Invalid email or password
        </div>
        """

    # Login successful — create token containing user email
    session_token = create_session_token(user.email)

    response = HTMLResponse("""
        <div class="success-message">
            ✅ Login successful! Redirecting...
        </div>
        <script>
            setTimeout(() => window.location.href = '/dashboard', 1000);
        </script>
    """)

    response.set_cookie(
        key="session",
        value=session_token,
        httponly=True,
        secure=False,
        samesite="lax"
    )

    return response


@app.get("/", response_class=HTMLResponse)
async def home(request: Request, session: Session = Depends(get_session)):
    user = get_current_user(request, session)
    if user:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)
    return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)


@app.get("/my-events", response_class=HTMLResponse)
async def my_events(request: Request, session: Session = Depends(get_session)):
    user = get_current_user(request, session)
    if not user:
        return RedirectResponse("/login", status_code=302)

    events_created = []
    if user.role == "club":
        events_created = user.hosted_events

    events_signed_up = []
    if user.role == "student":
        events_signed_up = user.attending_events

    return templates.TemplateResponse(
        "my-events.html",
        {
            "request": request,
            "user": user,
            "events_created": events_created,
            "events_signed_up": events_signed_up,
        },
    )


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Show the login page"""
    user = get_current_user(request)

    # If already logged in, redirect to dashboard
    if user:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)

    return templates.TemplateResponse("login.html", {
        "request": request
    })


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    session: Session = Depends(get_session)
):
    user = get_current_user(request, session)

    if not user:
        return RedirectResponse("/login", status_code=status.HTTP_302_FOUND)

    events = []
    if user.role == "student":

        signed_up_ids = session.exec(
            select(UserEventLink.event_id).where(
                UserEventLink.user_id == user.id)
        ).all()

        if signed_up_ids:
            events = session.exec(
                select(Event).where(Event.id.not_in(  # type: ignore
                    signed_up_ids))  # type: ignore
            ).all()
        else:
            events = session.exec(select(Event)).all()

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "events": events
    })


@app.post("/logout", response_class=HTMLResponse)
async def logout():
    """Handle logout"""
    response = RedirectResponse(
        url="/login", status_code=status.HTTP_302_FOUND)

    # Delete the session cookie
    response.delete_cookie("session")

    return response


@app.get("/fragments/nav", response_class=HTMLResponse)
async def nav_fragment(request: Request, session: Session = Depends(get_session)):
    user = get_current_user(request, session)
    return templates.TemplateResponse("fragments/nav.html", {
        "request": request,
        "user": user
    })


@app.post("/events/create", response_class=HTMLResponse)
async def create_event(
    request: Request,
    name: str = Form(...),
    description: str | None = Form(None),
    hours: int = Form(...),
    location: str | None = Form(None),
    date: str = Form(...),
    session: Session = Depends(get_session)
):
    # Get current user
    user = get_current_user(request, session)
    if not user or user.role != "club":
        return HTMLResponse("<div class='error-message'>❌ Unauthorized</div>", status_code=403)

    event_date = datetime.fromisoformat(date)

    event = Event(
        name=name,
        description=description,
        hours=hours,
        location=location,
        club_id=user.id,
        date=event_date
    )
    session.add(event)
    session.commit()
    session.refresh(event)

    html = f"""
    <div class="success-message">
        ✅ Event '{event.name}' created successfully!
    </div>
    <script>
            setTimeout(() => window.location.href = '/dashboard', 1000);
        </script>
    """
    return HTMLResponse(html)


@app.post("/events/signup/{event_id}", response_class=HTMLResponse)
async def signup_event(
    event_id: int,
    session: Session = Depends(get_session),
    request: Request = None  # type: ignore
):
    user = get_current_user(request, session)
    if not user or user.role != "student":
        return HTMLResponse("<div class='error-message'>❌ You must be logged in as a student</div>")

    event = session.get(Event, event_id)
    if not event:
        return HTMLResponse("<div class='error-message'>❌ Event not found</div>")

    if event not in user.attending_events:
        user.attending_events.append(event)
        session.add(user)
        session.commit()

    return HTMLResponse("<div class='success-message'>✅ Signed up!</div>")


@app.delete("/events/{event_id}/unsignup", response_class=HTMLResponse)
async def unsignup_event(
    event_id: int,
    session: Session = Depends(get_session),
    request: Request = None  # type: ignore
):
    user = get_current_user(request, session)
    if not user or user.role != "student":
        return HTMLResponse("<div class='error-message'>❌ You must be logged in as a student</div>")

    event = session.get(Event, event_id)
    if not event:
        return HTMLResponse("<div class='error-message'>❌ Event not found</div>")

    if event in user.attending_events:
        user.attending_events.remove(event)
        session.add(user)
        session.commit()
        return HTMLResponse("<div class='success-message'>✅ You have successfully unsigned from the event!</div>")

    return HTMLResponse("<div class='error-message'>❌ You were not signed up for this event</div>")


@app.delete("/events/{event_id}", response_class=HTMLResponse)
async def delete_event(event_id: int, session: Session = Depends(get_session), request: Request = None):  # type: ignore
    user = get_current_user(request, session)
    if not user or user.role != "club":
        return HTMLResponse("<div class='error-message'>❌ Unauthorized</div>", status_code=403)

    event = session.get(Event, event_id)
    if not event:
        return HTMLResponse("<div class='error-message'>❌ Event not found</div>", status_code=404)

    if event.club_id != user.id:
        return HTMLResponse("<div class='error-message'>❌ You can only delete your own events</div>", status_code=403)

    session.delete(event)
    session.commit()
    return HTMLResponse("<div class='success-message'>✅ Event deleted!</div>")


@app.get("/events/{event_id}/edit", response_class=HTMLResponse)
async def edit_event_page(event_id: int, request: Request, session: Session = Depends(get_session)):
    user = get_current_user(request, session)
    event = session.get(Event, event_id)

    if not user or user.role != "club" or not event or event.club_id != user.id:
        return HTMLResponse("<div class='error-message'>❌ Unauthorized or Event Not Found</div>", status_code=403)

    return templates.TemplateResponse("edit-event.html", {
        "request": request,
        "user": user,
        "event": event
    })


@app.patch("/events/{event_id}/update", response_class=HTMLResponse)
async def update_event(
    event_id: int,
    name: str = Form(...),
    description: str | None = Form(None),
    hours: int = Form(...),
    location: str | None = Form(None),
    date: str = Form(...),
    session: Session = Depends(get_session),
    request: Request = None  # type: ignore
):
    user = get_current_user(request, session)
    event = session.get(Event, event_id)

    if not user or user.role != "club" or not event or event.club_id != user.id:
        return HTMLResponse("<div class='error-message'>❌ Unauthorized</div>", status_code=403)

    event.name = name
    event.description = description
    event.hours = hours
    event.location = location
    event.date = datetime.fromisoformat(date)

    session.add(event)
    session.commit()
    session.refresh(event)

    html = f"""
<div class='success-message'>✅ Event '{event.name}' updated successfully!</div>
<script>
            setTimeout(() => window.location.href = '/my-events', 1000);
        </script>
"""

    return HTMLResponse(html)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="localhost",
        port=8000,
        reload=True
    )
