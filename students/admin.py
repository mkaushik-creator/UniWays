from django.contrib import admin
from .models import (
    Student, Faculty, Subject, Attendance, Assignment,
    AssignmentSubmission, Timetable, Notice, StudyMaterial
)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('user', 'student_id', 'department', 'year_of_study', 'phone', 'address')
    list_filter = ('department', 'year_of_study')
    search_fields = ('user__phone', 'student_id', 'user__email', 'user__full_name')


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ('user', 'faculty_id', 'department', 'phone', 'office_room')
    list_filter = ('department',)
    search_fields = ('user__phone', 'faculty_id', 'user__email', 'user__full_name')


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'department', 'credits', 'faculty')
    list_filter = ('department', 'credits')
    search_fields = ('code', 'name')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'date', 'status', 'marked_by')
    list_filter = ('status', 'date', 'subject')
    search_fields = ('student__user__phone', 'student__user__full_name', 'subject__name')
    date_hierarchy = 'date'


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'due_date', 'created_by', 'created_at')
    list_filter = ('subject', 'due_date', 'created_at')
    search_fields = ('title', 'description')
    date_hierarchy = 'due_date'


@admin.register(AssignmentSubmission)
class AssignmentSubmissionAdmin(admin.ModelAdmin):
    list_display = ('assignment', 'student', 'submitted_at', 'status', 'marks')
    list_filter = ('status', 'submitted_at')
    search_fields = ('assignment__title', 'student__user__phone', 'student__user__full_name')
    date_hierarchy = 'submitted_at'


@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = ('subject', 'day', 'start_time', 'end_time', 'room', 'faculty')
    list_filter = ('day', 'subject', 'faculty')
    ordering = ('day', 'start_time')


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ('title', 'notice_type', 'priority', 'posted_by', 'created_at')
    list_filter = ('notice_type', 'priority', 'created_at')
    search_fields = ('title', 'content')
    date_hierarchy = 'created_at'


@admin.register(StudyMaterial)
class StudyMaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'material_type', 'uploaded_by', 'uploaded_at')
    list_filter = ('material_type', 'subject', 'uploaded_at')
    search_fields = ('title', 'description')
    date_hierarchy = 'uploaded_at'

