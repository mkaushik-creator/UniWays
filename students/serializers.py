from rest_framework import serializers
from accounts.models import User
from .models import (
    Student, Faculty, Subject, Attendance, Assignment,
    AssignmentSubmission, Timetable, Notice, StudyMaterial
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'phone', 'email', 'full_name']


class FacultySerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Faculty
        fields = ['id', 'user', 'faculty_id', 'department', 'phone', 'office_room']


class SubjectSerializer(serializers.ModelSerializer):
    faculty = FacultySerializer(read_only=True)

    class Meta:
        model = Subject
        fields = ['id', 'code', 'name', 'description', 'department', 'credits', 'faculty']


class StudentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Student
        fields = [
            'id', 'user', 'student_id', 'department', 'year_of_study',
            'phone', 'address', 'cgpa', 'profile_picture'
        ]


class AttendanceSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)
    subject = SubjectSerializer(read_only=True)
    marked_by = FacultySerializer(read_only=True)

    class Meta:
        model = Attendance
        fields = ['id', 'student', 'subject', 'date', 'status', 'marked_by', 'remarks']


class AssignmentSerializer(serializers.ModelSerializer):
    subject = SubjectSerializer(read_only=True)
    created_by = FacultySerializer(read_only=True)

    class Meta:
        model = Assignment
        fields = [
            'id', 'title', 'description', 'subject', 'due_date',
            'max_marks', 'assignment_file', 'created_by', 'created_at'
        ]


class AssignmentSubmissionSerializer(serializers.ModelSerializer):
    assignment = AssignmentSerializer(read_only=True)
    student = StudentSerializer(read_only=True)
    graded_by = FacultySerializer(read_only=True)

    class Meta:
        model = AssignmentSubmission
        fields = [
            'id', 'assignment', 'student', 'submission_file',
            'submitted_at', 'status', 'marks', 'feedback', 'graded_by', 'graded_at'
        ]


class TimetableSerializer(serializers.ModelSerializer):
    subject = SubjectSerializer(read_only=True)
    faculty = FacultySerializer(read_only=True)

    class Meta:
        model = Timetable
        fields = ['id', 'subject', 'day', 'start_time', 'end_time', 'room', 'faculty']


class NoticeSerializer(serializers.ModelSerializer):
    posted_by = FacultySerializer(read_only=True)

    class Meta:
        model = Notice
        fields = [
            'id', 'title', 'content', 'notice_type', 'priority',
            'posted_by', 'attachment', 'created_at', 'is_active'
        ]


class StudyMaterialSerializer(serializers.ModelSerializer):
    subject = SubjectSerializer(read_only=True)
    uploaded_by = FacultySerializer(read_only=True)

    class Meta:
        model = StudyMaterial
        fields = [
            'id', 'title', 'description', 'subject', 'material_type',
            'file', 'video_url', 'duration', 'page_count',
            'uploaded_by', 'uploaded_at'
        ]

