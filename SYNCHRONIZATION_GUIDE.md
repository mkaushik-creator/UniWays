# Data Synchronization Guide

## Overview

The UniWays system ensures that all changes made by faculty automatically reflect in the student dashboard. This is achieved through shared database models and a unified data architecture.

## How Synchronization Works

### 1. Shared Models Architecture

Both the `students` and `faculty` apps use the same database models defined in `students/models.py`:

```python
# All models are defined in students/models.py
- Student
- Faculty
- Subject
- Attendance
- Assignment
- AssignmentSubmission
- Timetable
- Notice
- StudyMaterial
```

The `faculty` app imports these models:
```python
# faculty/models.py
from students.models import (
    Student, Faculty, Subject, Attendance, Assignment,
    AssignmentSubmission, Timetable, Notice, StudyMaterial
)
```

### 2. Single Database

Both apps connect to the same SQLite database (`db.sqlite3`), ensuring:
- All data is stored in one location
- No data duplication
- Immediate consistency

### 3. Real-time Updates

When faculty makes changes through the API:

1. **Faculty creates/updates/deletes** via `/api/faculty/`
2. **Changes are saved** to the shared database
3. **Students immediately see** the changes via `/api/student/`

No additional synchronization mechanism is needed because both apps read from and write to the same database tables.

## Synchronization Examples

### Example 1: Assignment Creation

**Faculty Action:**
```http
POST /api/faculty/assignments/
{
  "title": "Midterm Project",
  "subject_id": 1,
  "due_date": "2024-02-15T23:59:59Z",
  "max_marks": 100
}
```

**Result:**
- Assignment is created in the database
- Immediately available at `/api/student/assignments/`
- Students can see it in their dashboard
- Students can submit their work

### Example 2: Attendance Marking

**Faculty Action:**
```http
POST /api/faculty/attendance/bulk_mark/
{
  "date": "2024-01-15",
  "subject_id": 1,
  "attendance": [
    {"student_id": 1, "status": "present"},
    {"student_id": 2, "status": "absent"}
  ]
}
```

**Result:**
- Attendance records are created/updated
- Student 1 sees updated attendance percentage
- Student 2 sees updated attendance percentage
- Both students can view their attendance via `/api/student/attendance/`

### Example 3: Study Material Upload

**Faculty Action:**
```http
POST /api/faculty/study-materials/
{
  "title": "Lecture 1: Introduction",
  "subject_id": 1,
  "material_type": "video",
  "video_url": "https://youtube.com/..."
}
```

**Result:**
- Study material is saved to database
- Immediately available at `/api/student/study-materials/`
- Students can access it in their dashboard
- Appears in both notes and lecture-video sections

### Example 4: Notice Posting

**Faculty Action:**
```http
POST /api/faculty/notices/
{
  "title": "Midterm Exam Schedule",
  "content": "The exam will be held on...",
  "notice_type": "announcement",
  "priority": "high"
}
```

**Result:**
- Notice is created and marked as active
- Immediately visible at `/api/student/notices/`
- Students see it in their dashboard
- Appears in notices list sorted by priority

## Data Flow Diagram

```
┌─────────────────┐
│  Faculty API    │
│  /api/faculty/  │
└────────┬────────┘
         │
         │ Create/Update/Delete
         ▼
┌─────────────────┐
│   Database     │
│  (db.sqlite3)   │
│                 │
│  - Assignments  │
│  - Attendance   │
│  - Notices      │
│  - Materials    │
│  - Timetable    │
└────────┬────────┘
         │
         │ Read (automatic)
         ▼
┌─────────────────┐
│  Student API    │
│ /api/student/   │
└─────────────────┘
```

## Ensuring Synchronization

### Best Practices

1. **Use the API**: Always use the API endpoints rather than direct database access
2. **Check Permissions**: Ensure faculty has proper permissions to modify records
3. **Validate Data**: All data is validated through serializers
4. **Handle Errors**: Check API responses for errors

### Testing Synchronization

1. **Create a test assignment** via faculty API:
   ```bash
   curl -X POST http://localhost:8000/api/faculty/assignments/ \
     -H "Authorization: Token FACULTY_TOKEN" \
     -F "title=Test Assignment" \
     -F "subject_id=1" \
     -F "due_date=2024-02-01T23:59:59Z"
   ```

2. **Verify it appears** in student API:
   ```bash
   curl http://localhost:8000/api/student/assignments/ \
     -H "Authorization: Token STUDENT_TOKEN"
   ```

3. **Check student dashboard**: The assignment should appear immediately

## Common Scenarios

### Scenario 1: Faculty Updates Assignment Due Date

**Before:**
- Assignment due: 2024-02-01
- Students see: Due date 2024-02-01

**Faculty Action:**
```http
PATCH /api/faculty/assignments/1/
{
  "due_date": "2024-02-05T23:59:59Z"
}
```

**After:**
- Assignment due: 2024-02-05
- Students immediately see: Updated due date 2024-02-05

### Scenario 2: Faculty Grades Submission

**Before:**
- Submission status: "submitted"
- Student sees: "Pending grading"

**Faculty Action:**
```http
POST /api/faculty/submissions/1/grade/
{
  "marks": 85.5,
  "feedback": "Good work!"
}
```

**After:**
- Submission status: "graded"
- Student immediately sees: Marks (85.5) and feedback

### Scenario 3: Faculty Posts Urgent Notice

**Faculty Action:**
```http
POST /api/faculty/notices/
{
  "title": "Class Cancelled Tomorrow",
  "priority": "urgent",
  "notice_type": "announcement"
}
```

**Result:**
- Notice appears at top of student notices list
- Marked with urgent priority
- Visible immediately to all students

## Troubleshooting

### Issue: Changes Not Appearing

**Possible Causes:**
1. **Cache**: Clear browser cache or use incognito mode
2. **Permissions**: Check if faculty has permission to modify
3. **API Error**: Check API response for errors
4. **Database Lock**: Ensure database is not locked by another process

### Issue: Duplicate Records

**Solution:**
- Use `update_or_create` in bulk operations
- Check for existing records before creating

### Issue: Permission Denied

**Solution:**
- Ensure user is authenticated
- Check if user has Faculty profile
- Verify faculty is assigned to the subject/department

## Technical Details

### Model Relationships

All models maintain proper relationships:
- `Assignment.created_by` → `Faculty`
- `Attendance.marked_by` → `Faculty`
- `Notice.posted_by` → `Faculty`
- `StudyMaterial.uploaded_by` → `Faculty`

These relationships ensure:
- Faculty can only modify their own records
- Proper tracking of who made changes
- Data integrity

### Transaction Safety

Django's database transactions ensure:
- Atomic operations (all or nothing)
- Data consistency
- No partial updates

### Concurrency

SQLite handles concurrent reads well. For high-traffic scenarios, consider:
- PostgreSQL for better concurrency
- Database connection pooling
- Caching layer (Redis)

## Summary

The synchronization between faculty and student dashboards is **automatic and real-time** because:

1. ✅ Shared database models
2. ✅ Single database instance
3. ✅ Same data source
4. ✅ No middleware needed
5. ✅ Immediate consistency

No additional configuration or synchronization mechanism is required. The architecture ensures that any change made by faculty is immediately visible to students.

