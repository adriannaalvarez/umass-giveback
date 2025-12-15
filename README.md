# UMass GiveBack - Volunteer Event Management System

A full-stack web application for managing volunteer events at UMass. Students can browse and sign up for volunteer opportunities, while clubs can create and manage events.


## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## Installation & Setup

### Step 1: Extract the Project Files

Unzip the submission file to your desired location.

### Step 2: Install Dependencies

Install all required Python packages:
```bash
pip install fastapi uvicorn sqlmodel itsdangerous jinja2 python-multipart
```

### Step 3: Verify Project Structure

Ensure your project directory contains:
```
project/
├── main.py
├── models.py
├── database.py
├── auth.py
├── database.db (created automatically on first run)
├── static/
│   └── styles.css
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── my-events.html
│   ├── edit-event.html
│   └── fragments/
│       └── nav.html
└── README.md
```

## Running the Application

### Start the Server

Run the application using:
```bash
python main.py
```

The server will start on `http://localhost:8000`

You should see output similar to:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://localhost:8000
```

### Access the Application

Open your web browser and navigate to:
```
http://localhost:8000
```

## Testing the Application

### Pre-seeded Test Accounts

The application comes with two pre-seeded test accounts:

#### Student Account
- **Email**: `student@example.com`
- **Password**: `fakepassword`
- **Access**: Browse and sign up for events

#### Club Account
- **Email**: `club@example.com`
- **Password**: `fakepassword`
- **Access**: Create, edit, and delete events

### Test Scenarios

#### 1. Test Student Workflow
1. Login with student credentials
2. View available events on the dashboard
3. Click "Sign Up" on an event
4. Navigate to "My Events" to see signed-up events
5. Click "Unsign Up" to remove yourself from an event

#### 2. Test Club Workflow
1. Login with club credentials
2. Create a new event using the form on the dashboard
   - Fill in: Name, Description, Date/Time, Duration (1-12 hours), Location
3. Navigate to "My Events" to see created events
4. Click "Edit" to modify an event
5. Click "Delete" to remove an event

#### 3. Test CRUD Operations
- **Create**: Club creates a new event
- **Read**: View events on dashboard or My Events page
- **Update**: Club edits an existing event
- **Delete**: Club deletes an event


## Stopping the Server

To stop the server, press `Ctrl+C` in the terminal where it's running.

## Notes

- Sessions expire after 1 hour of inactivity
- The database is automatically seeded with test data on first run
- All passwords are stored in plain text (for educational purposes only - NOT production-ready)
