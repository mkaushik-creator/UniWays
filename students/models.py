from django.db import models
from accounts.models import User
from django.core.validators import FileExtensionValidator
from django.utils import timezone


class Student(models.Model):
    """Student profile extending User model"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student')
    student_id = models.CharField(max_length=50, unique=True, help_text="Unique student ID (e.g., STU-2024-001)")
    department = models.CharField(max_length=100, help_text="Department name")
    year_of_study = models.CharField(max_length=20, choices=[
        ('1st Year', '1st Year'),
        ('2nd Year', '2nd Year'),
        ('3rd Year', '3rd Year'),
        ('4th Year', '4th Year'),
        ('Graduate', 'Graduate'),
    ])
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    cgpa = models.DecimalField(max_digits=3, decimal_places=2, default=0.00, help_text="Current CGPA")
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.full_name} ({self.student_id})"

    @property
    def full_name(self):
        return self.user.full_name


class Faculty(models.Model):
    """Faculty/Teacher profile extending User model"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='faculty')
    faculty_id = models.CharField(max_length=50, unique=True)
    department = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True, null=True)
    office_room = models.CharField(max_length=50, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Faculty"

    def __str__(self):
        return f"{self.user.full_name} ({self.faculty_id})"

    @property
    def full_name(self):
        return self.user.full_name


class Subject(models.Model):
    """Subject/Course model"""
    code = models.CharField(max_length=20, unique=True, help_text="Subject code (e.g., CS101)")
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    department = models.CharField(max_length=100)
    credits = models.IntegerField(default=3)
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True, related_name='subjects')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['code', 'name']

    def __str__(self):
        return f"{self.code} - {self.name}"


class Attendance(models.Model):
    """Student attendance record"""
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='absent')
    marked_by = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name='marked_attendances')
    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', 'student']
        unique_together = ['student', 'subject', 'date']
        verbose_name_plural = "Attendance"

    def __str__(self):
        return f"{self.student} - {self.subject} - {self.date} ({self.status})"

    @staticmethod
    def get_attendance_percentage(student, subject):
        """Calculate attendance percentage for a student in a subject"""
        total_classes = Attendance.objects.filter(subject=subject).values('date').distinct().count()
        if total_classes == 0:
            return 0
        attended_classes = Attendance.objects.filter(
            student=student,
            subject=subject,
            status__in=['present', 'late']
        ).count()
        return round((attended_classes / total_classes) * 100, 2) if total_classes > 0 else 0


class Assignment(models.Model):
    """Assignment/Homework model"""
    title = models.CharField(max_length=200)
    description = models.TextField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='assignments')
    due_date = models.DateTimeField()
    max_marks = models.IntegerField(default=100)
    assignment_file = models.FileField(
        upload_to='assignments/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'txt'])]
    )
    created_by = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name='created_assignments')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-due_date', '-created_at']

    def __str__(self):
        return f"{self.title} - {self.subject}"

    @property
    def is_overdue(self):
        return timezone.now() > self.due_date


class AssignmentSubmission(models.Model):
    """Student assignment submission"""
    STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('graded', 'Graded'),
        ('late', 'Late Submission'),
        ('rejected', 'Rejected'),
    ]

    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='assignment_submissions')
    submission_file = models.FileField(
        upload_to='submissions/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'txt', 'zip', 'rar'])]
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='submitted')
    marks = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    feedback = models.TextField(blank=True, null=True)
    graded_by = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True, related_name='graded_submissions')
    graded_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-submitted_at']
        unique_together = ['assignment', 'student']

    def __str__(self):
        return f"{self.student} - {self.assignment.title}"

    def save(self, *args, **kwargs):
        if self.assignment.is_overdue and self.status == 'submitted':
            self.status = 'late'
        super().save(*args, **kwargs)


class Timetable(models.Model):
    """Class timetable/schedule"""
    DAY_CHOICES = [
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
        ('sunday', 'Sunday'),
    ]

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='timetable_entries')
    day = models.CharField(max_length=20, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=50, help_text="Room number or location")
    year = models.CharField(max_length=20, blank=True, null=True, help_text="Year for which the class is held (e.g., 1st Year, 2nd Year)")
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True, related_name='timetable_slots')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['day', 'start_time']
        unique_together = ['day', 'start_time', 'room']

    def __str__(self):
        return f"{self.subject} - {self.get_day_display()} ({self.start_time} - {self.end_time})"


class Notice(models.Model):
    """Notices/Announcements"""
    NOTICE_TYPE_CHOICES = [
        ('announcement', 'Announcement'),
        ('deadline', 'Deadline'),
        ('event', 'Event'),
        ('general', 'General'),
    ]

    PRIORITY_CHOICES = [
        ('high', 'High Priority'),
        ('medium', 'Medium Priority'),
        ('low', 'Low Priority'),
        ('urgent', 'Urgent'),
    ]

    title = models.CharField(max_length=200)
    content = models.TextField()
    notice_type = models.CharField(max_length=20, choices=NOTICE_TYPE_CHOICES, default='general')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    posted_by = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True, related_name='posted_notices')
    attachment = models.FileField(upload_to='notices/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at', '-priority']

    def __str__(self):
        return f"{self.title} - {self.get_notice_type_display()}"


class StudyMaterial(models.Model):
    """Study materials (videos, notes, etc.)"""
    MATERIAL_TYPE_CHOICES = [
        ('video', 'Lecture Video'),
        ('notes', 'Notes/Documents'),
        ('slide', 'Presentation Slides'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='study_materials')
    material_type = models.CharField(max_length=20, choices=MATERIAL_TYPE_CHOICES, default='notes')
    file = models.FileField(
        upload_to='study_materials/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'ppt', 'pptx', 'mp4', 'avi', 'mov'])]
    )
    video_url = models.URLField(blank=True, null=True, help_text="For external video links (YouTube, etc.)")
    duration = models.CharField(max_length=20, blank=True, null=True, help_text="For videos: e.g., '45 min'")
    page_count = models.IntegerField(blank=True, null=True, help_text="For documents: number of pages")
    uploaded_by = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name='uploaded_materials')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-uploaded_at', 'subject']

    def __str__(self):
        return f"{self.title} - {self.subject} ({self.get_material_type_display()})"

