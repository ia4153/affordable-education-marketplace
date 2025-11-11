# Affordable Education Marketplace

A comparison platform for finding teachers, tuitions, and coaching centers with transparent fees, reviews, and distance-based search.

## Quick Start

### 1. Start the Backend Server

Open a terminal/PowerShell in the project root and run:

```powershell
cd backend
$env:FLASK_ENV="development"
$env:DATABASE_URL="sqlite:///affordable_education.db"
$env:PYTHONPATH="C:\certificates\website\backend"
venv\Scripts\python run.py
```

The backend will start at **http://localhost:5000**

### 2. Open the Frontend

Open the HTML files directly in your browser:

- **Homepage**: `frontend/index.html`
- **Find Teachers**: `frontend/listings.html`
- **Sign Up/Login**: `frontend/auth.html`
- **Scholarships**: `frontend/scholarships.html`

Or navigate to:
```
file:///C:/certificates/website/frontend/index.html
```

### 3. Seed Sample Data (First Time Only)

If you haven't seeded data yet, run:

```powershell
cd backend
$env:PYTHONPATH="C:\certificates\website\backend"
$env:FLASK_ENV="development"
$env:DATABASE_URL="sqlite:///affordable_education.db"
venv\Scripts\python scripts\seed.py
```

## Features

- **Teacher Profiles**: Browse teachers with transparent fee information
- **Student Reviews**: Read and submit reviews for teachers
- **Fee Comparison**: Filter and sort by hourly rates
- **Distance Search**: Find teachers near you
- **Online Courses**: Browse course listings
- **Scholarship Suggestions**: Get personalized scholarship recommendations
- **Inquiry System**: Contact teachers directly

## API Endpoints

The backend API runs on `http://localhost:5000`:

- `GET /api/teachers` - List teachers with filters
- `GET /api/teachers/<id>` - Get teacher details
- `POST /api/teachers/<id>/reviews` - Submit a review
- `POST /api/teachers/<id>/inquiries` - Send an inquiry
- `GET /api/courses` - List courses
- `GET /api/scholarships` - Get scholarship suggestions
- `POST /auth/signup` - Register new user
- `POST /auth/login` - Login
- `POST /auth/logout` - Logout

## Testing

Run backend tests:
```powershell
cd backend
$env:FLASK_ENV="testing"
$env:DATABASE_URL="sqlite:///:memory:"
venv\Scripts\pytest
```

## Requirements

- Python 3.9+
- Flask backend dependencies (see `backend/requirements.txt`)
- Modern web browser for frontend


