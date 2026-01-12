# Complete Project Guide - Backend + Frontend

## 🚀 Quick Start - See Your Complete Project

### Step 1: Activate Virtual Environment
```powershell
.\venv\Scripts\Activate.ps1
```

### Step 2: Create a Superuser (First Time Only)
```bash
python manage.py createsuperuser
```
**Enter:**
- Phone number (e.g., `+1234567890`)
- Email (optional)
- Full name
- Password

### Step 3: Run the Django Server
```bash
python manage.py runserver
```

You should see:
```
Starting development server at http://127.0.0.1:8000/
```

### Step 4: Access Your Project

Open your browser and visit:

#### 🎯 Main Entry Points:

1. **Admin Panel** (Create users, manage data)
   - URL: `http://127.0.0.1:8000/admin/`
   - Login with superuser credentials

2. **Student Login Page**
   - URL: `http://127.0.0.1:8000/accounts/login/`
   - Login with student credentials

3. **Student Dashboard** (After login)
   - URL: `http://127.0.0.1:8000/student/dashboard/`
   - Shows: Attendance, Assignments, Notices, etc.

4. **API Endpoints** (For testing/development)
   - API Root: `http://127.0.0.1:8000/api/`
   - Student API: `http://127.0.0.1:8000/api/student/`
   - Faculty API: `http://127.0.0.1:8000/api/faculty/`
   - Auth API: `http://127.0.0.1:8000/api/auth/`

---

## 📱 Complete Frontend Pages

### Student Dashboard Pages:

1. **Dashboard** - `http://127.0.0.1:8000/student/dashboard/`
   - Overview, statistics, recent notices

2. **Attendance** - `http://127.0.0.1:8000/student/attendance/`
   - View attendance by subject

3. **Assignments** - `http://127.0.0.1:8000/student/assignments/`
   - View and submit assignments

4. **Timetable** - `http://127.0.0.1:8000/student/timetable/`
   - View class schedule

5. **Notices** - `http://127.0.0.1:8000/student/notices/`
   - View announcements

6. **Study Material** - `http://127.0.0.1:8000/student/study-material/`
   - Access study materials

7. **Notes** - `http://127.0.0.1:8000/student/notes/`
   - View notes and documents

8. **Lecture Videos** - `http://127.0.0.1:8000/student/lecture-video/`
   - Watch lecture videos

9. **Profile** - `http://127.0.0.1:8000/student/profile/`
   - View student profile

---

## 🔧 Setup Complete Project (First Time)

### 1. Create Test Data via Admin

1. Go to `http://127.0.0.1:8000/admin/`
2. Login with superuser
3. Create test data:

   **Create a Student:**
   - Go to "Users" → Add User
   - Enter phone, email, full_name, password
   - Go to "Students" → Add Student
   - Link to the user, enter student_id, department, etc.

   **Create a Faculty:**
   - Go to "Users" → Add User
   - Go to "Faculty" → Add Faculty
   - Link to the user, enter faculty_id, department, etc.

   **Create Subjects:**
   - Go to "Subjects" → Add Subject
   - Enter code, name, department, assign faculty

   **Create Assignments, Notices, etc.**
   - Use the admin panel to add test data

### 2. Test the Complete Flow

1. **Login as Student:**
   - Go to `http://127.0.0.1:8000/accounts/login/`
   - Use phone number and password
   - You'll be redirected to dashboard

2. **Navigate Through Pages:**
   - Use the sidebar to navigate
   - All pages are connected and working

3. **Test Features:**
   - View attendance
   - Submit assignments
   - View timetable
   - Check notices

---

## 🌐 API Testing (Optional)

### Using Browser:
- Visit: `http://127.0.0.1:8000/api/student/students/`
- You'll see the browsable API interface

### Using Postman/curl:
```bash
# Register a student
curl -X POST http://127.0.0.1:8000/api/auth/register/student/ \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+1234567890",
    "email": "student@example.com",
    "full_name": "John Doe",
    "password": "password123",
    "confirm_password": "password123",
    "student_id": "STU-001",
    "department": "Computer Science",
    "year_of_study": "2nd Year"
  }'
```

---

## 📂 Project Structure Overview

```
Your Project/
├── backend/          # Django project settings
├── accounts/         # Authentication (User model, login/register APIs)
├── students/         # Student models, views, APIs
├── faculty/          # Faculty APIs
├── templates/        # HTML templates (Frontend)
│   ├── students/     # Student dashboard pages
│   ├── faculty/      # Faculty pages
│   └── auth/         # Login/Register pages
├── static/           # CSS, JS, Images
│   ├── css/
│   ├── js/
│   └── images/
├── media/            # User uploads (created automatically)
└── db.sqlite3        # Database
```

---

## 🎨 Frontend Features

- ✅ Responsive design
- ✅ Sidebar navigation
- ✅ Dashboard with statistics
- ✅ Forms with CSRF protection
- ✅ File uploads (assignments, submissions)
- ✅ Profile pages
- ✅ All pages connected and working

---

## 🔗 How Everything Connects

1. **User visits** → Django serves HTML templates
2. **Forms submit** → Django views process data
3. **API calls** → REST Framework handles JSON requests
4. **Database** → SQLite stores all data
5. **Static files** → CSS/JS/images served by Django

---

## 🐛 Troubleshooting

### Can't see pages?
- Make sure server is running: `python manage.py runserver`
- Check URL: `http://127.0.0.1:8000` (not port 5500)

### Login not working?
- Create a user in admin panel first
- Use phone number as username
- Check that user has Student/Faculty profile

### Static files not loading?
- Run: `python manage.py collectstatic`
- Check `DEBUG = True` in settings.py

### Database errors?
- Run: `python manage.py migrate`
- Check migrations are applied

---

## ✅ You're All Set!

Your complete project is ready:
- ✅ Backend APIs working
- ✅ Frontend pages connected
- ✅ Database configured
- ✅ Authentication working
- ✅ All features integrated

**Just run `python manage.py runserver` and start exploring!** 🚀

