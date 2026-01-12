# UniWays Backend API

Django REST Framework backend for UniWays application with Student and Faculty authentication.

## Features

- Student Registration and Login
- Faculty Registration and Login
- User Profile Management
- RESTful API endpoints
- CORS enabled for frontend integration

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

3. Create a superuser (optional):
```bash
python manage.py createsuperuser
```

4. Run the development server:
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Authentication

#### Student Registration
- **POST** `/api/auth/register/student/`
- **Body:**
  ```json
  {
    "phone": "1234567890",
    "email": "student@example.com",
    "full_name": "John Doe",
    "password": "password123",
    "confirm_password": "password123",
    "enrollment_number": "EN001",
    "course": "Computer Science",
    "semester": "3"
  }
  ```

#### Faculty Registration
- **POST** `/api/auth/register/faculty/`
- **Body:**
  ```json
  {
    "phone": "9876543210",
    "email": "faculty@example.com",
    "full_name": "Jane Smith",
    "password": "password123",
    "confirm_password": "password123",
    "employee_id": "EMP001",
    "department": "Computer Science",
    "designation": "Professor"
  }
  ```

#### Student Login
- **POST** `/api/auth/login/student/`
- **Body:**
  ```json
  {
    "phone": "1234567890",
    "password": "password123"
  }
  ```

#### Faculty Login
- **POST** `/api/auth/login/faculty/`
- **Body:**
  ```json
  {
    "phone": "9876543210",
    "password": "password123"
  }
  ```

#### Student Profile
- **GET** `/api/auth/profile/student/`
- **Requires:** Authentication

#### Faculty Profile
- **GET** `/api/auth/profile/faculty/`
- **Requires:** Authentication

#### Logout
- **POST** `/api/auth/logout/`
- **Requires:** Authentication

## Models

### User
- `phone` (unique, used for login)
- `email`
- `full_name`
- `password` (hashed)

### Student
- `user` (OneToOne with User)
- `enrollment_number`
- `course`
- `semester`

### Faculty
- `user` (OneToOne with User)
- `employee_id`
- `department`
- `designation`

## Admin Panel

Access the Django admin panel at `http://localhost:8000/admin/` to manage users, students, and faculty.

## CORS Configuration

CORS is configured to allow requests from:
- `http://localhost:8000`
- `http://127.0.0.1:8000`

To add more origins, update `CORS_ALLOWED_ORIGINS` in `backend/settings.py`.

