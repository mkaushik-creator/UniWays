# Django Student Dashboard - Backend Setup Guide

## 📋 Overview

This document provides complete instructions for setting up and running the Django backend for the Student Dashboard project.

## 📁 Project Structure

```
Main Frontend/
├── student_dashboard/          # Main Django project
│   ├── settings.py            # Django settings
│   ├── urls.py                # Main URL configuration
│   └── wsgi.py                # WSGI configuration
├── students/                   # Main Django app
│   ├── models.py              # Database models
│   ├── views.py               # View logic
│   ├── urls.py                # App URL routes
│   ├── admin.py               # Admin configuration
│   ├── serializers.py         # API serializers
│   ├── api_views.py           # API viewsets
│   ├── api_urls.py            # API routes
│   └── fixtures/              # Sample data
│       └── sample_data.json
├── templates/                  # Django templates
│   └── students/              # Student page templates
│       ├── base.html          # Base template
│       ├── dashboard.html
│       ├── attendance.html
│       ├── assignments.html
│       ├── timetable.html
│       ├── notices.html
│       ├── profile.html
│       ├── study-material.html
│       ├── notes.html
│       └── lecture-video.html
├── static/                     # Static files (CSS, JS, Images)
├── media/                      # User uploaded files
└── manage.py                   # Django management script
```

## 🚀 Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Install Dependencies

```bash
pip install django djangorestframework pillow
```

### Step 2: Database Setup

Run migrations to create database tables:

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 3: Create Superuser (Optional)

Create an admin user to access Django admin panel:

```bash
python manage.py createsuperuser
```

### Step 4: Load Sample Data (Optional)

Load sample data for testing:

```bash
python manage.py loaddata students/fixtures/sample_data.json
```

**Note:** The fixture data includes:
- 2 Students (users: john_doe, jane_smith)
- 4 Faculty members
- 4 Subjects (Mathematics, Computer Networks, Database Management, Web Development)
- 3 Assignments
- 6 Attendance records
- 5 Timetable entries
- 3 Notices
- 4 Study Materials

**Important:** You'll need to set passwords for users manually:
1. Go to Django admin: `http://localhost:8000/admin/`
2. Navigate to Users
3. Edit each user and set their password

### Step 5: Collect Static Files

Collect all static files:

```bash
python manage.py collectstatic --noinput
```

### Step 6: Run Development Server

```bash
python manage.py runserver
```

The application will be available at: `http://127.0.0.1:8000/`

## 🔗 URL Routes

### Student Pages

- `/student/` - Redirects to dashboard
- `/student/dashboard/` - Student dashboard
- `/student/attendance/` - Attendance overview
- `/student/assignments/` - Assignments list and submission
- `/student/timetable/` - Class timetable
- `/student/notices/` - Notices and announcements
- `/student/study-material/` - Study material main page
- `/student/notes/` - Study notes
- `/student/lecture-video/` - Lecture videos
- `/student/profile/` - Student profile

### API Endpoints

- `/api/students/` - Student profiles
- `/api/subjects/` - Subjects list
- `/api/attendance/` - Attendance records
- `/api/assignments/` - Assignments
- `/api/submissions/` - Assignment submissions
- `/api/timetable/` - Timetable
- `/api/notices/` - Notices
- `/api/study-materials/` - Study materials

## 📊 Models Overview

### Student
- User profile for students
- Fields: student_id, department, year_of_study, phone, address, cgpa, profile_picture

### Faculty
- User profile for faculty members
- Fields: faculty_id, department, phone, office_room, profile_picture

### Subject
- Course/subject information
- Fields: code, name, description, department, credits, faculty

### Attendance
- Student attendance records
- Fields: student, subject, date, status (present/absent/late/excused), marked_by, remarks

### Assignment
- Assignment/homework details
- Fields: title, description, subject, due_date, max_marks, assignment_file, created_by

### AssignmentSubmission
- Student assignment submissions
- Fields: assignment, student, submission_file, submitted_at, status, marks, feedback, graded_by

### Timetable
- Class schedule
- Fields: subject, day, start_time, end_time, room, faculty

### Notice
- Notices and announcements
- Fields: title, content, notice_type, priority, posted_by, attachment, is_active

### StudyMaterial
- Study materials (videos, notes, slides)
- Fields: title, description, subject, material_type, file, video_url, duration, page_count, uploaded_by

## 🎨 Template Integration

All templates are located in `templates/students/` and extend from `base.html`.

The base template includes:
- Sidebar navigation
- Topbar with search and profile
- Static files loading (CSS, JS)

Each template uses Django template tags:
- `{% extends 'students/base.html' %}`
- `{% load static %}`
- `{% url 'students:view_name' %}`
- `{% for ... %}`, `{% if ... %}`

## ⚙️ Static Files Configuration

Static files are configured in `settings.py`:

```python
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
    BASE_DIR / 'css',
    BASE_DIR / 'js',
    BASE_DIR / 'images',
]
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

Ensure your static files (CSS, JS, images) are in the root directory:
- `css/`
- `js/`
- `images/`

## 🔐 Authentication

All student views require authentication. The `LoginRequiredMixin` is used in all class-based views.

Login redirects are configured:
- `LOGIN_URL = '/accounts/login/'`
- `LOGIN_REDIRECT_URL = '/student/'`

## 📝 Key Features

### Dashboard
- Overview statistics (attendance, assignments)
- Recent notices
- Quick actions

### Attendance
- Overall attendance percentage
- Subject-wise attendance breakdown
- Total classes and attended count

### Assignments
- List all assignments
- Submit assignments with file upload
- View submission status and grades
- Download assignment files

### Timetable
- Weekly and daily views
- Organized by day and time
- Shows subject, faculty, and room

### Notices
- Filter by type (announcement, deadline, event)
- Search functionality
- Priority indicators
- Pagination support

### Study Materials
- Videos (embedded or file-based)
- Notes and documents (PDF downloads)
- Subject-wise organization

### Profile
- Personal information
- Academic details
- Statistics overview

## 🛠️ Admin Panel

Access the Django admin at: `http://localhost:8000/admin/`

All models are registered and can be managed through the admin interface.

## 🔧 Customization

### Adding New Fields

1. Update the model in `students/models.py`
2. Create and run migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
3. Update the template to display the new field
4. Update serializers if using API

### Modifying Views

Views are in `students/views.py`. All views use class-based views for better organization.

### API Customization

API views are in `students/api_views.py` using Django REST Framework.

## 📦 Production Deployment

For production:

1. Set `DEBUG = False` in `settings.py`
2. Update `ALLOWED_HOSTS`
3. Use a production database (PostgreSQL recommended)
4. Configure proper static file serving (whitenoise or CDN)
5. Set up proper media file storage (AWS S3, etc.)
6. Use environment variables for sensitive settings
7. Set a strong `SECRET_KEY`

## 🐛 Troubleshooting

### Static files not loading
- Run `python manage.py collectstatic`
- Check `STATIC_URL` and `STATIC_ROOT` in settings
- Verify file paths in templates

### Template not found
- Ensure `templates/` directory is in the correct location
- Check `TEMPLATES` configuration in `settings.py`
- Verify template path in views

### Database errors
- Run migrations: `python manage.py migrate`
- Check database connection in `settings.py`

### Media files not accessible
- Ensure `MEDIA_URL` and `MEDIA_ROOT` are configured
- Check URL configuration includes media serving in development

## 📚 Additional Resources

- Django Documentation: https://docs.djangoproject.com/
- Django REST Framework: https://www.django-rest-framework.org/
- Project Structure: Follow Django best practices

## 📝 Notes

- **Login/Register**: Backend for login and register is NOT included as per requirements
- **Fixtures**: Sample data is provided but passwords need to be set manually
- **File Uploads**: Ensure `media/` directory exists and has write permissions
- **Static Files**: In production, use a proper static file serving solution

## ✨ Next Steps

1. Set up authentication views (login/register) if needed
2. Customize models and fields as per requirements
3. Add additional features as needed
4. Configure email settings for notifications
5. Add logging for better debugging
6. Set up testing framework

---

**Generated for:** Student Dashboard Project  
**Date:** December 2024

