# Django Student Dashboard - Project Structure

## 📂 Complete File Structure

```
Main Frontend/
│
├── manage.py                          # Django management script
├── db.sqlite3                         # SQLite database (created after migrations)
├── BACKEND_SETUP.md                   # This setup guide
├── PROJECT_STRUCTURE.md               # This file - project structure
├── README.md                          # Project README
│
├── student_dashboard/                 # Main Django project directory
│   ├── __init__.py
│   ├── settings.py                    # Django settings configuration
│   ├── urls.py                        # Main URL routing
│   ├── wsgi.py                        # WSGI application
│   └── asgi.py                        # ASGI application
│
├── students/                          # Main Django app
│   ├── __init__.py
│   ├── admin.py                       # Django admin configuration
│   ├── apps.py                        # App configuration
│   ├── models.py                      # Database models
│   ├── views.py                       # View logic (class-based views)
│   ├── urls.py                        # App URL routes
│   ├── serializers.py                 # Django REST Framework serializers
│   ├── api_views.py                   # API viewsets
│   ├── api_urls.py                    # API routes
│   └── fixtures/                      # Sample data fixtures
│       └── sample_data.json           # Sample fixture data
│
├── templates/                         # Django templates directory
│   └── students/                      # Student page templates
│       ├── base.html                  # Base template with sidebar/nav
│       ├── dashboard.html             # Dashboard page
│       ├── attendance.html            # Attendance overview
│       ├── assignments.html           # Assignments list & submission
│       ├── timetable.html             # Class timetable (weekly/daily)
│       ├── notices.html               # Notices and announcements
│       ├── profile.html               # Student profile
│       ├── study-material.html        # Study material main page
│       ├── notes.html                 # Study notes
│       └── lecture-video.html         # Lecture videos
│
├── static/                            # Static files (collected - production)
│
├── staticfiles/                       # Collected static files (after collectstatic)
│
├── media/                             # User uploaded files directory
│   ├── profiles/                      # Profile pictures
│   ├── assignments/                   # Assignment files
│   ├── submissions/                   # Student submissions
│   ├── notices/                       # Notice attachments
│   └── study_materials/               # Study materials
│
├── css/                               # CSS files (source)
│   ├── style.css                      # Main stylesheet
│   ├── dashboard.css                  # Dashboard styles
│   ├── notices.css                    # Notices styles
│   └── profile.css                    # Profile styles
│
├── js/                                # JavaScript files (source)
│   └── main.js                        # Main JavaScript
│
├── images/                            # Image files (source)
│   ├── logo.png
│   ├── favicon.png
│   └── uniway.jpg
│
└── pages/                             # Original HTML files (reference)
    ├── student/
    │   ├── dashboard.html
    │   ├── attendance.html
    │   ├── assignments.html
    │   ├── timetable.html
    │   ├── notices.html
    │   ├── profile.html
    │   ├── study-material.html
    │   ├── notes.html
    │   └── lecture-video.html
    └── auth/                          # Auth pages (not implemented)
        └── ...
```

## 📋 Key Files Explained

### Core Django Files

#### `manage.py`
- Django management script
- Run migrations, create superuser, runserver, etc.

#### `student_dashboard/settings.py`
- Main Django configuration
- Installed apps, middleware, database, static files, media files
- REST Framework settings
- Login/logout URLs

#### `student_dashboard/urls.py`
- Main URL routing
- Includes student app URLs and API URLs
- Serves media/static files in development

### App Files (`students/`)

#### `models.py`
Contains all database models:
- `Student` - Student profiles
- `Faculty` - Faculty profiles
- `Subject` - Courses/subjects
- `Attendance` - Attendance records
- `Assignment` - Assignments
- `AssignmentSubmission` - Student submissions
- `Timetable` - Class schedule
- `Notice` - Notices/announcements
- `StudyMaterial` - Study materials (videos, notes)

#### `views.py`
Class-based views for all student pages:
- `StudentDashboardView` - Dashboard
- `AttendanceListView` - Attendance
- `AssignmentListView` - Assignments
- `submit_assignment` - Assignment submission handler
- `TimetableListView` - Timetable
- `NoticeListView` - Notices
- `StudyMaterialListView` - Study materials
- `NotesListView` - Notes
- `LectureVideoListView` - Videos
- `ProfileView` - Student profile

#### `urls.py`
URL patterns for student pages:
- `/student/` - Index redirect
- `/student/dashboard/` - Dashboard
- `/student/attendance/` - Attendance
- `/student/assignments/` - Assignments
- `/student/assignments/<id>/submit/` - Submit assignment
- `/student/timetable/` - Timetable
- `/student/notices/` - Notices
- `/student/study-material/` - Study materials
- `/student/notes/` - Notes
- `/student/lecture-video/` - Videos
- `/student/profile/` - Profile

#### `admin.py`
Django admin configuration for all models with:
- List display
- Filters
- Search fields
- Date hierarchy

#### `serializers.py`
DRF serializers for API:
- `StudentSerializer`
- `FacultySerializer`
- `SubjectSerializer`
- `AttendanceSerializer`
- `AssignmentSerializer`
- `AssignmentSubmissionSerializer`
- `TimetableSerializer`
- `NoticeSerializer`
- `StudyMaterialSerializer`

#### `api_views.py`
API viewsets:
- `StudentViewSet` - Student profiles
- `SubjectViewSet` - Subjects
- `AttendanceViewSet` - Attendance with summary
- `AssignmentViewSet` - Assignments with submit action
- `AssignmentSubmissionViewSet` - Submissions
- `TimetableViewSet` - Timetable with weekly view
- `NoticeViewSet` - Notices with filtering
- `StudyMaterialViewSet` - Study materials with type filtering

#### `api_urls.py`
API routing using DRF routers:
- `/api/students/` - Students
- `/api/subjects/` - Subjects
- `/api/attendance/` - Attendance
- `/api/assignments/` - Assignments
- `/api/submissions/` - Submissions
- `/api/timetable/` - Timetable
- `/api/notices/` - Notices
- `/api/study-materials/` - Study materials

### Templates (`templates/students/`)

All templates extend `base.html` and use Django template tags.

#### `base.html`
- Base template with sidebar navigation
- Topbar with search and profile
- Static files loading
- Active link highlighting
- Student context display

#### Individual Page Templates
- Use Django template tags: `{% for %}`, `{% if %}`, `{% url %}`
- Display dynamic data from views
- Handle empty states
- Pagination support (notices)

### Static Files

#### CSS (`css/`)
- `style.css` - Main stylesheet
- Component-specific CSS files

#### JavaScript (`js/`)
- `main.js` - Main JavaScript
- Template-specific JS in templates

#### Images (`images/`)
- Logo, favicon, and other images

### Fixtures

#### `students/fixtures/sample_data.json`
Sample data including:
- 2 Students
- 4 Faculty members
- 4 Subjects
- 3 Assignments
- 6 Attendance records
- 5 Timetable entries
- 3 Notices
- 4 Study Materials

**Note:** Passwords need to be set manually in Django admin.

## 🔄 Data Flow

1. **User Request** → URL routing (`urls.py`)
2. **View Processing** → Business logic (`views.py`)
3. **Database Query** → Models (`models.py`)
4. **Template Rendering** → Templates (`templates/`)
5. **Response** → HTML with static files

## 🗄️ Database Schema

```
User (Django built-in)
  ├── Student (OneToOne)
  └── Faculty (OneToOne)

Subject
  ├── Attendance (ForeignKey)
  ├── Assignment (ForeignKey)
  ├── Timetable (ForeignKey)
  └── StudyMaterial (ForeignKey)

Assignment
  └── AssignmentSubmission (ForeignKey)

Notice
  └── posted_by → Faculty (ForeignKey)

Timetable
  ├── subject → Subject (ForeignKey)
  └── faculty → Faculty (ForeignKey)
```

## 📝 Important Notes

1. **Templates Location**: `templates/` at project root (configured in settings)
2. **Static Files**: Source files in `css/`, `js/`, `images/` directories
3. **Media Files**: Uploaded files stored in `media/` directory
4. **Fixtures**: Load with `python manage.py loaddata students/fixtures/sample_data.json`
5. **Migrations**: Run `python manage.py makemigrations` and `python manage.py migrate`
6. **Static Collection**: Run `python manage.py collectstatic` for production

## 🚀 Quick Start

1. Install dependencies: `pip install django djangorestframework pillow`
2. Run migrations: `python manage.py migrate`
3. Load fixtures: `python manage.py loaddata students/fixtures/sample_data.json`
4. Create superuser: `python manage.py createsuperuser`
5. Set user passwords in admin
6. Collect static: `python manage.py collectstatic`
7. Run server: `python manage.py runserver`
8. Access: `http://127.0.0.1:8000/student/dashboard/`

---

**Last Updated:** December 2024

