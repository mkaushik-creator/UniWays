# Quick Start Guide

## Navigating to the Project Directory

**Important:** The project folder name contains an ampersand (`&`), which requires special handling in Windows Command Prompt.

### Option 1: Use Quotes (Recommended)
```cmd
cd "D:\with student & faculty backend"
```

### Option 2: Use PowerShell (Easier)
```powershell
cd "D:\with student & faculty backend"
```
PowerShell handles paths with special characters better than CMD.

### Option 3: Use Short Path Name
```cmd
cd D:\WITHST~1
```
(If Windows has created a short name for the folder)

## Setup Steps

### 1. Activate Virtual Environment

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser (Optional)
```bash
python manage.py createsuperuser
```

### 5. Run Development Server
```bash
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000/`

## Access Points

- **Admin Panel:** http://127.0.0.1:8000/admin/
- **Student Dashboard:** http://127.0.0.1:8000/student/dashboard/
- **API Root:** http://127.0.0.1:8000/api/

## Common Issues

### Issue: "The system cannot find the path specified"
**Solution:** Always use quotes around paths with special characters:
```cmd
cd "D:\with student & faculty backend"
```

### Issue: ModuleNotFoundError
**Solution:** Make sure virtual environment is activated and dependencies are installed:
```bash
pip install -r requirements.txt
```

### Issue: Database errors
**Solution:** Run migrations:
```bash
python manage.py migrate
```
