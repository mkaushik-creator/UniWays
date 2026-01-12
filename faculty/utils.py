"""Utility helpers for faculty-specific operations."""
from django.db.models import Q

from students.models import Subject


def get_faculty_subjects(faculty):
    """
    Return all subjects that belong to a faculty member.

    Includes subjects explicitly assigned via Subject.faculty and
    the subjects the faculty is scheduled to teach via Timetable.
    """
    if faculty is None:
        return Subject.objects.none()

    return Subject.objects.filter(
        Q(faculty=faculty) | Q(timetable_entries__faculty=faculty)
    ).distinct().order_by('code')


def subject_belongs_to_faculty(subject, faculty):
    """Helper to check if a subject is associated with the faculty."""
    if subject is None or faculty is None:
        return False
    return get_faculty_subjects(faculty).filter(pk=subject.pk).exists()

