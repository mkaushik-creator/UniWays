"""
Faculty app models - importing shared models from students app.
All models are shared between student and faculty dashboards.
"""
from students.models import (
    Student, Faculty, Subject, Attendance, Assignment,
    AssignmentSubmission, Timetable, Notice, StudyMaterial
)

__all__ = [
    'Student', 'Faculty', 'Subject', 'Attendance', 'Assignment',
    'AssignmentSubmission', 'Timetable', 'Notice', 'StudyMaterial'
]

