"""
Faculty serializers with write permissions for CRUD operations.
These serializers allow faculty to create, update, and delete records.
"""
from rest_framework import serializers
from accounts.models import User
from students.models import (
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
        fields = ['id', 'user', 'faculty_id', 'department', 'phone', 'office_room', 'profile_picture']


class StudentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Student
        fields = [
            'id', 'user', 'student_id', 'department', 'year_of_study',
            'phone', 'address', 'cgpa', 'profile_picture'
        ]


class SubjectSerializer(serializers.ModelSerializer):
    faculty = FacultySerializer(read_only=True)

    class Meta:
        model = Subject
        fields = ['id', 'code', 'name', 'description', 'department', 'credits', 'faculty']
        read_only_fields = ['id']


class AttendanceSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)
    subject = SubjectSerializer(read_only=True)
    marked_by = FacultySerializer(read_only=True)
    student_id = serializers.PrimaryKeyRelatedField(
        queryset=Student.objects.all(),
        source='student',
        write_only=True,
        required=True
    )
    subject_id = serializers.PrimaryKeyRelatedField(
        queryset=Subject.objects.all(),
        source='subject',
        write_only=True,
        required=True
    )

    class Meta:
        model = Attendance
        fields = [
            'id', 'student', 'student_id', 'subject', 'subject_id',
            'date', 'status', 'marked_by', 'remarks'
        ]
        read_only_fields = ['id', 'marked_by']


class AssignmentSerializer(serializers.ModelSerializer):
    subject = SubjectSerializer(read_only=True)
    created_by = FacultySerializer(read_only=True)
    subject_id = serializers.PrimaryKeyRelatedField(
        queryset=Subject.objects.all(),
        source='subject',
        write_only=True,
        required=True
    )

    class Meta:
        model = Assignment
        fields = [
            'id', 'title', 'description', 'subject', 'subject_id',
            'due_date', 'max_marks', 'assignment_file', 'created_by', 'created_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at']


class AssignmentSubmissionSerializer(serializers.ModelSerializer):
    assignment = AssignmentSerializer(read_only=True)
    student = StudentSerializer(read_only=True)
    graded_by = FacultySerializer(read_only=True)
    assignment_id = serializers.PrimaryKeyRelatedField(
        queryset=Assignment.objects.all(),
        source='assignment',
        write_only=True,
        required=False
    )
    student_id = serializers.PrimaryKeyRelatedField(
        queryset=Student.objects.all(),
        source='student',
        write_only=True,
        required=False
    )

    class Meta:
        model = AssignmentSubmission
        fields = [
            'id', 'assignment', 'assignment_id', 'student', 'student_id',
            'submission_file', 'submitted_at', 'status', 'marks',
            'feedback', 'graded_by', 'graded_at'
        ]
        read_only_fields = ['id', 'submitted_at', 'graded_by', 'graded_at']


class TimetableSerializer(serializers.ModelSerializer):
    subject = SubjectSerializer(read_only=True)
    faculty = FacultySerializer(read_only=True)
    subject_id = serializers.PrimaryKeyRelatedField(
        queryset=Subject.objects.all(),
        source='subject',
        write_only=True,
        required=True
    )
    faculty_id = serializers.PrimaryKeyRelatedField(
        queryset=Faculty.objects.all(),
        source='faculty',
        write_only=True,
        required=False,
        allow_null=True
    )

    class Meta:
        model = Timetable
        fields = [
            'id', 'subject', 'subject_id', 'day', 'start_time',
            'end_time', 'room', 'faculty', 'faculty_id'
        ]
        read_only_fields = ['id']


class NoticeSerializer(serializers.ModelSerializer):
    posted_by = FacultySerializer(read_only=True)

    class Meta:
        model = Notice
        fields = [
            'id', 'title', 'content', 'notice_type', 'priority',
            'posted_by', 'attachment', 'created_at', 'is_active'
        ]
        read_only_fields = ['id', 'posted_by', 'created_at']


class StudyMaterialSerializer(serializers.ModelSerializer):
    subject = SubjectSerializer(read_only=True)
    uploaded_by = FacultySerializer(read_only=True)
    subject_id = serializers.PrimaryKeyRelatedField(
        queryset=Subject.objects.all(),
        source='subject',
        write_only=True,
        required=True
    )

    class Meta:
        model = StudyMaterial
        fields = [
            'id', 'title', 'description', 'subject', 'subject_id',
            'material_type', 'file', 'video_url', 'duration',
            'page_count', 'uploaded_by', 'uploaded_at'
        ]
        read_only_fields = ['id', 'uploaded_by', 'uploaded_at']

