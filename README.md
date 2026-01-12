# Student & Faculty Management System

A comprehensive Django-based web application for managing student and faculty dashboards with integrated backend APIs.

## Project Structure

```
.
├── backend/              # Main Django project configuration
│   ├── settings.py       # Project settings (all apps configured)
│   ├── urls.py          # Main URL routing
│   ├── wsgi.py          # WSGI configuration
│   └── asgi.py          # ASGI configuration
│
├── accounts/            # Authentication app
│   ├── models.py       # Custom User model
│   ├── views.py        # Registration & login API views
│   ├── serializers.py  # User, Student, Faculty serializers
│   └── urls.py         # Auth API endpoints
│
├── students/           # Student dashboard app
│   ├── models.py       # Student, Faculty, Subject, Attendance, Assignment, etc.
│   ├── views.py        # Student web views (dashboard, attendance, etc.)
│   ├── api_views.py    # Student API viewsets
│   ├── serializers.py  # Student API serializers
│   ├── urls.py         # Student web URLs
│   ├── api_urls.py     # Student API URLs
│   └── auth_views.py   # Placeholder login views
│
├── faculty/            # Faculty dashboard app
│   ├── models.py     # Imports models from students app
│   ├── views.py       # Faculty web views
│   ├── api_views.py   # Faculty API viewsets (full CRUD)
│   ├── serializers.py # Faculty API serializers
│   ├── urls.py        # Faculty web URLs
│   └── api_urls.py    # Faculty API URLs
│
├── templates/          # HTML templates
│   ├── students/      # Student dashboard templates
│   ├── faculty/       # Faculty dashboard templates
│   └── auth/          # Authentication templates
│
├── static/             # Static files
│   ├── css/           # Stylesheets
│   ├── js/            # JavaScript files
│   └── images/        # Images and assets
│
├── media/              # User uploaded files (created automatically)
├── manage.py           # Django management script
└── requirements.txt    # Python dependencies

```

## Features

### Backend APIs

#### Authentication (`/api/auth/`)
- Student registration: `POST /api/auth/register/student/`
- Faculty registration: `POST /api/auth/register/faculty/`
- Student login: `POST /api/auth/login/student/`
- Faculty login: `POST /api/auth/login/faculty/`
- Profile endpoints: `GET /api/auth/profile/student/` or `/profile/faculty/`
- Logout: `POST /api/auth/logout/`

#### Student API (`/api/student/`)
- Students: `GET /api/student/students/` (read-only)
- Subjects: `GET /api/student/subjects/`
- Attendance: `GET /api/student/attendance/` with summary endpoint
- Assignments: `GET /api/student/assignments/` with submit action
- Submissions: `GET /api/student/submissions/`
- Timetable: `GET /api/student/timetable/` with weekly view
- Notices: `GET /api/student/notices/` with filtering
- Study Materials: `GET /api/student/study-materials/` with type filtering

#### Faculty API (`/api/faculty/`)
- Faculty profile: `GET /api/faculty/faculty/`
- Students: `GET /api/faculty/students/` (read-only, filtered by department)
- Subjects: Full CRUD operations
- Attendance: Full CRUD with bulk marking
- Assignments: Full CRUD with submissions view
- Submissions: View and grade submissions
- Timetable: Full CRUD with weekly and my_classes views
- Notices: Full CRUD with toggle_active action
- Study Materials: Full CRUD with by_type filtering

### Web Views

#### Student Dashboard (`/student/`)
- Dashboard: `/student/dashboard/`
- Attendance: `/student/attendance/`
- Assignments: `/student/assignments/`
- Timetable: `/student/timetable/`
- Notices: `/student/notices/`
- Study Material: `/student/study-material/`
- Notes: `/student/notes/`
- Lecture Videos: `/student/lecture-video/`
- Profile: `/student/profile/`

#### Faculty Dashboard (`/faculty/`)
- Currently API-only (web views can be added as needed)

## Setup Instructions

### 1. Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### 2. Install Dependencies

```bash
# Activate virtual environment (if using one)
# On Windows:
venv\Scripts\activate

# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

### 4. Run Development Server

```bash
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000/`

### 5. Access Points

- Admin Panel: `http://127.0.0.1:8000/admin/`
- Student Dashboard: `http://127.0.0.1:8000/student/dashboard/`
- API Root: `http://127.0.0.1:8000/api/`

## API Usage Examples

### Register a Student

```bash
POST /api/auth/register/student/
Content-Type: application/json

{
  "phone": "+1234567890",
  "email": "student@example.com",
  "full_name": "John Doe",
  "password": "password123",
  "confirm_password": "password123",
  "student_id": "STU-2024-001",
  "department": "Computer Science",
  "year_of_study": "2nd Year"
}
```

### Login as Student

```bash
POST /api/auth/login/student/
Content-Type: application/json

{
  "phone": "+1234567890",
  "password": "password123"
}
```

### Faculty Create Assignment

```bash
POST /api/faculty/assignments/
Content-Type: application/json
Authorization: Session <session_id>

{
  "title": "Assignment 1",
  "description": "Complete the exercises",
  "subject_id": 1,
  "due_date": "2024-12-31T23:59:59Z",
  "max_marks": 100
}
```

## Model Relationships

- **User** (Custom model in `accounts`): Base user with phone authentication
- **Student**: OneToOne with User, contains student-specific fields
- **Faculty**: OneToOne with User, contains faculty-specific fields
- **Subject**: Belongs to Faculty, has many Assignments, Attendances, etc.
- **Attendance**: Links Student, Subject, and Faculty (marked_by)
- **Assignment**: Created by Faculty, belongs to Subject
- **AssignmentSubmission**: Links Student and Assignment, graded by Faculty
- **Timetable**: Links Subject and Faculty for scheduling
- **Notice**: Posted by Faculty
- **StudyMaterial**: Uploaded by Faculty, belongs to Subject

## Key Features

1. **Unified Backend**: All backend code consolidated into one Django project
2. **Custom User Model**: Phone-based authentication instead of username
3. **Shared Models**: Student and Faculty models in `students` app, shared with `faculty` app
4. **RESTful APIs**: Complete REST API for both students and faculty
5. **Web Views**: Django template-based views for student dashboard
6. **File Uploads**: Support for assignments, submissions, study materials, and profile pictures
7. **CORS Enabled**: Configured for frontend integration

## Development Notes

- The project uses Django 5.2.8
- REST Framework for API endpoints
- CORS headers enabled for cross-origin requests
- SQLite database by default (can be changed in settings.py)
- Static files served from `static/` directory
- Media files stored in `media/` directory

## Troubleshooting

### Import Errors
If you see import errors, ensure:
1. Virtual environment is activated
2. All dependencies are installed: `pip install -r requirements.txt`
3. Django apps are properly registered in `backend/settings.py`

### Database Errors
If you see database errors:
1. Run migrations: `python manage.py migrate`
2. Check if models are properly defined
3. Verify AUTH_USER_MODEL is set to 'accounts.User'

### Static Files Not Loading
1. Run: `python manage.py collectstatic`
2. Check STATIC_URL and STATICFILES_DIRS in settings.py
3. Ensure DEBUG=True in development

## License

This project is for educational purposes.
