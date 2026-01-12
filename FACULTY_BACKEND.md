# Faculty Dashboard Backend API Documentation

## Overview

The Faculty Dashboard Backend provides a comprehensive REST API for faculty members to manage students, attendance, assignments, notices, study materials, and timetables. All changes made by faculty automatically sync with the student dashboard since they share the same database models.

## Base URL

```
/api/faculty/
```

## Authentication

All endpoints require authentication. Use Django's session authentication or token authentication.

## API Endpoints

### Faculty Profile

#### Get Current Faculty Profile
```
GET /api/faculty/faculty/me/
```

**Response:**
```json
{
  "id": 1,
  "user": {
    "id": 1,
    "username": "prof.smith",
    "email": "prof.smith@university.edu",
    "first_name": "John",
    "last_name": "Smith"
  },
  "faculty_id": "FAC-2024-001",
  "department": "Computer Science",
  "phone": "+1234567890",
  "office_room": "CS-205"
}
```

### Students

#### List Students
```
GET /api/faculty/students/
```

**Response:** List of all students (filtered by faculty's department if applicable)

#### Get Student Details
```
GET /api/faculty/students/{id}/
```

### Subjects

#### List Subjects
```
GET /api/faculty/subjects/
```

#### Create Subject
```
POST /api/faculty/subjects/
```

**Request Body:**
```json
{
  "code": "CS101",
  "name": "Introduction to Computer Science",
  "description": "Basic concepts of computer science",
  "department": "Computer Science",
  "credits": 3,
  "subject_id": 1
}
```

#### Update Subject
```
PUT /api/faculty/subjects/{id}/
PATCH /api/faculty/subjects/{id}/
```

#### Delete Subject
```
DELETE /api/faculty/subjects/{id}/
```

### Attendance

#### List Attendance Records
```
GET /api/faculty/attendance/
```

Returns attendance records for subjects taught by the current faculty.

#### Create Attendance Record
```
POST /api/faculty/attendance/
```

**Request Body:**
```json
{
  "student_id": 1,
  "subject_id": 1,
  "date": "2024-01-15",
  "status": "present",
  "remarks": "On time"
}
```

**Status Options:** `present`, `absent`, `late`, `excused`

#### Update Attendance
```
PUT /api/faculty/attendance/{id}/
PATCH /api/faculty/attendance/{id}/
```

#### Delete Attendance
```
DELETE /api/faculty/attendance/{id}/
```

#### Bulk Mark Attendance
```
POST /api/faculty/attendance/bulk_mark/
```

**Request Body:**
```json
{
  "date": "2024-01-15",
  "subject_id": 1,
  "attendance": [
    {
      "student_id": 1,
      "status": "present",
      "remarks": "On time"
    },
    {
      "student_id": 2,
      "status": "absent",
      "remarks": "No excuse"
    }
  ]
}
```

**Response:**
```json
{
  "message": "Attendance marked: 2 created, 0 updated",
  "created": 2,
  "updated": 0
}
```

#### Get Attendance by Subject
```
GET /api/faculty/attendance/by_subject/?subject_id=1
```

#### Get Attendance by Date
```
GET /api/faculty/attendance/by_date/?date=2024-01-15
```

### Assignments

#### List Assignments
```
GET /api/faculty/assignments/
```

Returns assignments created by the current faculty.

#### Create Assignment
```
POST /api/faculty/assignments/
```

**Request Body (multipart/form-data):**
```
title: "Assignment 1: Data Structures"
description: "Implement a binary search tree"
subject_id: 1
due_date: "2024-02-01T23:59:59Z"
max_marks: 100
assignment_file: [file]
```

#### Update Assignment
```
PUT /api/faculty/assignments/{id}/
PATCH /api/faculty/assignments/{id}/
```

#### Delete Assignment
```
DELETE /api/faculty/assignments/{id}/
```

#### Get Assignment Submissions
```
GET /api/faculty/assignments/{id}/submissions/
```

Returns all submissions for a specific assignment.

### Assignment Submissions

#### List Submissions
```
GET /api/faculty/submissions/
```

Returns all submissions for assignments created by the current faculty.

#### Grade Submission
```
POST /api/faculty/submissions/{id}/grade/
PATCH /api/faculty/submissions/{id}/grade/
```

**Request Body:**
```json
{
  "marks": 85.5,
  "feedback": "Good work! Consider improving the time complexity."
}
```

**Response:** Updated submission with graded status

### Timetable

#### List Timetable Entries
```
GET /api/faculty/timetable/
```

#### Create Timetable Entry
```
POST /api/faculty/timetable/
```

**Request Body:**
```json
{
  "subject_id": 1,
  "day": "monday",
  "start_time": "09:00:00",
  "end_time": "10:30:00",
  "room": "CS-101",
  "faculty_id": 1
}
```

**Day Options:** `monday`, `tuesday`, `wednesday`, `thursday`, `friday`, `saturday`, `sunday`

#### Update Timetable Entry
```
PUT /api/faculty/timetable/{id}/
PATCH /api/faculty/timetable/{id}/
```

#### Delete Timetable Entry
```
DELETE /api/faculty/timetable/{id}/
```

#### Get Weekly Timetable
```
GET /api/faculty/timetable/weekly/
```

**Response:**
```json
{
  "monday": [...],
  "tuesday": [...],
  "wednesday": [...],
  ...
}
```

#### Get My Classes
```
GET /api/faculty/timetable/my_classes/
```

Returns timetable entries for the current faculty.

### Notices

#### List Notices
```
GET /api/faculty/notices/
```

Returns all notices (faculty can see all, but only edit their own).

#### Create Notice
```
POST /api/faculty/notices/
```

**Request Body (multipart/form-data):**
```
title: "Midterm Exam Schedule"
content: "The midterm exam will be held on..."
notice_type: "announcement"
priority: "high"
attachment: [file] (optional)
is_active: true
```

**Notice Types:** `announcement`, `deadline`, `event`, `general`
**Priority Levels:** `high`, `medium`, `low`, `urgent`

#### Update Notice
```
PUT /api/faculty/notices/{id}/
PATCH /api/faculty/notices/{id}/
```

#### Delete Notice
```
DELETE /api/faculty/notices/{id}/
```

#### Toggle Notice Active Status
```
POST /api/faculty/notices/{id}/toggle_active/
```

### Study Materials

#### List Study Materials
```
GET /api/faculty/study-materials/
```

Returns study materials uploaded by the current faculty.

#### Create Study Material
```
POST /api/faculty/study-materials/
```

**Request Body (multipart/form-data):**
```
title: "Lecture 1: Introduction"
description: "Introduction to the course"
subject_id: 1
material_type: "video"
file: [file] (optional)
video_url: "https://youtube.com/..." (optional)
duration: "45 min" (optional)
page_count: 10 (optional)
```

**Material Types:** `video`, `notes`, `slide`, `other`

#### Update Study Material
```
PUT /api/faculty/study-materials/{id}/
PATCH /api/faculty/study-materials/{id}/
```

#### Delete Study Material
```
DELETE /api/faculty/study-materials/{id}/
```

#### Get Materials by Type
```
GET /api/faculty/study-materials/by_type/?type=video
```

## Data Synchronization

All changes made through the Faculty API automatically reflect in the Student Dashboard because:

1. **Shared Models**: Both apps use the same database models from `students.models`
2. **Real-time Updates**: Changes are immediately available to students
3. **Consistent Data**: Single source of truth for all data

### Example Flow

1. Faculty creates an assignment via `/api/faculty/assignments/`
2. Assignment is saved to the database
3. Students can immediately see it via `/api/student/assignments/`
4. When faculty marks attendance, students see updated attendance percentages
5. When faculty uploads study materials, students can access them instantly

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
```json
{
  "error": "Error message describing what went wrong"
}
```

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action."
}
```

### 404 Not Found
```json
{
  "detail": "Not found."
}
```

## Permissions

- Faculty can only modify records they created (assignments, notices, study materials)
- Faculty can mark attendance for subjects they teach
- Faculty can grade submissions for their assignments
- Faculty can view all students in their department

## Testing the API

### Using cURL

```bash
# Get faculty profile
curl -X GET http://localhost:8000/api/faculty/faculty/me/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json"

# Create assignment
curl -X POST http://localhost:8000/api/faculty/assignments/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -F "title=Assignment 1" \
  -F "description=Complete this assignment" \
  -F "subject_id=1" \
  -F "due_date=2024-02-01T23:59:59Z" \
  -F "max_marks=100"
```

### Using Python Requests

```python
import requests

BASE_URL = "http://localhost:8000/api/faculty"
headers = {
    "Authorization": "Token YOUR_TOKEN",
    "Content-Type": "application/json"
}

# Get faculty profile
response = requests.get(f"{BASE_URL}/faculty/me/", headers=headers)
print(response.json())

# Create assignment
data = {
    "title": "Assignment 1",
    "description": "Complete this assignment",
    "subject_id": 1,
    "due_date": "2024-02-01T23:59:59Z",
    "max_marks": 100
}
response = requests.post(f"{BASE_URL}/assignments/", json=data, headers=headers)
print(response.json())
```

## Notes

- All timestamps are in UTC
- File uploads are limited by Django's `FILE_UPLOAD_MAX_MEMORY_SIZE` setting
- Pagination is enabled (20 items per page by default)
- Use `?page=2` for paginated endpoints

