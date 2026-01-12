from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.db.models import Q, Count, Avg
from django.utils import timezone
from django.urls import reverse_lazy
from django.contrib import messages
from datetime import datetime, timedelta
from .models import (
    Student, Faculty, Subject, Attendance, Assignment,
    AssignmentSubmission, Timetable, Notice, StudyMaterial
)


class StudentDashboardView(LoginRequiredMixin, ListView):
    """Student Dashboard - Main landing page"""
    template_name = 'students/dashboard.html'
    context_object_name = 'notices'

    def get_queryset(self):
        """Get recent notices for dashboard"""
        return Notice.objects.filter(is_active=True).order_by('-created_at')[:5]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        
        # Calculate statistics
        if student:
            total_assignments = Assignment.objects.count()
            submitted_assignments = AssignmentSubmission.objects.filter(student=student).count()
            pending_assignments = total_assignments - submitted_assignments
            
            # Calculate overall attendance
            attendances = Attendance.objects.filter(student=student)
            if attendances.exists():
                total_classes = attendances.count()
                present_classes = attendances.filter(status__in=['present', 'late']).count()
                overall_attendance = round((present_classes / total_classes) * 100, 2) if total_classes > 0 else 0
            else:
                overall_attendance = 0
        else:
            total_assignments = 0
            submitted_assignments = 0
            pending_assignments = 0
            overall_attendance = 0

        context.update({
            'student': student,
            'overall_attendance': overall_attendance,
            'total_assignments': total_assignments,
            'submitted_assignments': submitted_assignments,
            'pending_assignments': pending_assignments,
            'recent_notices': Notice.objects.filter(is_active=True).order_by('-created_at')[:3],
        })
        return context


class AttendanceListView(LoginRequiredMixin, ListView):
    """Student Attendance page"""
    template_name = 'students/attendance.html'
    context_object_name = 'attendance_list'

    def get_queryset(self):
        """Get attendance grouped by subject"""
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            return []
        
        # Get unique subjects for this student
        subjects = Subject.objects.filter(
            attendances__student=student
        ).distinct()
        
        attendance_data = []
        for subject in subjects:
            attendances = Attendance.objects.filter(student=student, subject=subject)
            total_classes = attendances.count()
            attended = attendances.filter(status__in=['present', 'late']).count()
            percentage = round((attended / total_classes) * 100, 2) if total_classes > 0 else 0
            
            attendance_data.append({
                'subject': subject,
                'total_classes': total_classes,
                'attended': attended,
                'percentage': percentage,
            })
        
        return attendance_data

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        
        # Calculate overall attendance
        if student:
            attendances = Attendance.objects.filter(student=student)
            if attendances.exists():
                total_classes = attendances.count()
                present_classes = attendances.filter(status__in=['present', 'late']).count()
                overall_attendance = round((present_classes / total_classes) * 100, 2) if total_classes > 0 else 0
            else:
                overall_attendance = 0
        else:
            overall_attendance = 0

        context['student'] = student
        context['overall_attendance'] = overall_attendance
        return context


class AssignmentListView(LoginRequiredMixin, ListView):
    """Student Assignments page"""
    template_name = 'students/assignments.html'
    context_object_name = 'assignments'

    def get_queryset(self):
        """Get all assignments with submission status"""
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        
        assignments = Assignment.objects.all().order_by('-due_date')
        assignment_data = []
        
        for assignment in assignments:
            submission = None
            if student:
                submission = AssignmentSubmission.objects.filter(
                    assignment=assignment,
                    student=student
                ).first()
            
            assignment_data.append({
                'assignment': assignment,
                'submission': submission,
                'is_submitted': submission is not None,
                'is_overdue': assignment.is_overdue and submission is None,
            })
        
        return assignment_data

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        context['student'] = student
        return context


@login_required
def submit_assignment(request, assignment_id):
    """Handle assignment submission"""
    if request.method == 'POST':
        assignment = get_object_or_404(Assignment, id=assignment_id)
        student = get_object_or_404(Student, user=request.user)
        
        # Check if already submitted
        submission, created = AssignmentSubmission.objects.get_or_create(
            assignment=assignment,
            student=student,
            defaults={
                'submission_file': request.FILES.get('submission_file'),
                'status': 'submitted' if not assignment.is_overdue else 'late',
            }
        )
        
        if not created:
            submission.submission_file = request.FILES.get('submission_file')
            submission.status = 'submitted' if not assignment.is_overdue else 'late'
            submission.save()
        
        return redirect('students:assignments')
    
    return redirect('students:assignments')


class TimetableListView(LoginRequiredMixin, ListView):
    """Student Timetable page"""
    template_name = 'students/timetable.html'
    context_object_name = 'timetable'
    model = Timetable

    def get_queryset(self):
        """Get all timetable entries ordered by day and time"""
        return Timetable.objects.all().order_by('day', 'start_time')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        context['student'] = student
        context['days'] = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']
        context['subjects'] = Subject.objects.all().order_by('name')
        context['faculty'] = Faculty.objects.all().order_by('user__full_name')
        # Generate time slots for table display
        context['time_slots'] = [
            '09:00 - 10:00', '10:00 - 11:00', '11:00 - 12:00',
            '13:00 - 14:00', '14:00 - 15:00', '15:00 - 16:00'
        ]
        return context


class TimetableCreateView(LoginRequiredMixin, CreateView):
    """Create new timetable entry"""
    model = Timetable
    template_name = 'students/timetable_form.html'
    fields = ['subject', 'day', 'start_time', 'end_time', 'room', 'faculty']
    success_url = reverse_lazy('students:timetable')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        context['student'] = student
        context['subjects'] = Subject.objects.all().order_by('name')
        context['faculty'] = Faculty.objects.all().order_by('user__full_name')
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Timetable entry added successfully!')
        return super().form_valid(form)


class TimetableUpdateView(LoginRequiredMixin, UpdateView):
    """Update timetable entry"""
    model = Timetable
    template_name = 'students/timetable_form.html'
    fields = ['subject', 'day', 'start_time', 'end_time', 'room', 'faculty']
    success_url = reverse_lazy('students:timetable')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        context['student'] = student
        context['subjects'] = Subject.objects.all().order_by('name')
        context['faculty'] = Faculty.objects.all().order_by('user__full_name')
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Timetable entry updated successfully!')
        return super().form_valid(form)


class TimetableDeleteView(LoginRequiredMixin, DeleteView):
    """Delete timetable entry"""
    model = Timetable
    template_name = 'students/timetable_confirm_delete.html'
    success_url = reverse_lazy('students:timetable')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        context['student'] = student
        return context

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Timetable entry deleted successfully!')
        return super().delete(request, *args, **kwargs)


class NoticeListView(LoginRequiredMixin, ListView):
    """Student Notices page"""
    template_name = 'students/notices.html'
    context_object_name = 'notices'
    paginate_by = 10

    def get_queryset(self):
        """Get all active notices, optionally filtered by type"""
        notices = Notice.objects.filter(is_active=True).order_by('-created_at', '-priority')
        
        notice_type = self.request.GET.get('type', 'all')
        if notice_type != 'all':
            notices = notices.filter(notice_type=notice_type)
        
        search_query = self.request.GET.get('search', '')
        if search_query:
            notices = notices.filter(
                Q(title__icontains=search_query) |
                Q(content__icontains=search_query)
            )
        
        return notices

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        context['student'] = student
        context['current_filter'] = self.request.GET.get('type', 'all')
        return context


class StudyMaterialListView(LoginRequiredMixin, ListView):
    """Study Material main page"""
    template_name = 'students/study-material.html'
    context_object_name = 'materials'

    def get_queryset(self):
        """Get all study materials grouped by type"""
        return StudyMaterial.objects.all().order_by('-uploaded_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        context['student'] = student
        return context


class NotesListView(LoginRequiredMixin, ListView):
    """Study Notes page"""
    template_name = 'students/notes.html'
    context_object_name = 'notes'

    def get_queryset(self):
        """Get all notes/documents"""
        return StudyMaterial.objects.filter(
            material_type__in=['notes', 'slide', 'other']
        ).order_by('-uploaded_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        context['student'] = student
        return context


class LectureVideoListView(LoginRequiredMixin, ListView):
    """Lecture Videos page"""
    template_name = 'students/lecture-video.html'
    context_object_name = 'videos'

    def get_queryset(self):
        """Get all video materials"""
        return StudyMaterial.objects.filter(material_type='video').order_by('-uploaded_at')

    def get_context_data(self, **kwargs):
        import re
        context = super().get_context_data(**kwargs)
        try:
            student = Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            student = None
        context['student'] = student
        
        # Convert YouTube URLs to embed format
        videos = context.get('videos', [])
        for video in videos:
            if video.video_url:
                url = video.video_url
                # If already an embed URL, skip
                if 'youtube.com/embed' in url:
                    continue
                # Extract video ID from watch URL or short URL
                watch_match = re.search(r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([a-zA-Z0-9_-]+)', url)
                if watch_match:
                    video_id = watch_match.group(1)
                    video.video_url = f'https://www.youtube.com/embed/{video_id}'
        
        return context


class ProfileView(LoginRequiredMixin, DetailView):
    """Student Profile page"""
    template_name = 'students/profile.html'
    context_object_name = 'student_profile'

    def get_object(self):
        """Get the student profile for current user"""
        try:
            return Student.objects.get(user=self.request.user)
        except Student.DoesNotExist:
            return None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        student = self.get_object()
        
        if student:
            # Calculate statistics
            total_courses = Subject.objects.filter(
                attendances__student=student
            ).distinct().count()
            
            attendances = Attendance.objects.filter(student=student)
            if attendances.exists():
                total_classes = attendances.count()
                present_classes = attendances.filter(status__in=['present', 'late']).count()
                attendance_percentage = round((present_classes / total_classes) * 100, 2) if total_classes > 0 else 0
            else:
                attendance_percentage = 0
            
            total_assignments = AssignmentSubmission.objects.filter(student=student).count()
            achievements = 5  # Placeholder for achievements
        else:
            total_courses = 0
            attendance_percentage = 0
            total_assignments = 0
            achievements = 0
        
        context.update({
            'student': student,
            'total_courses': total_courses,
            'attendance_percentage': attendance_percentage,
            'total_assignments': total_assignments,
            'achievements': achievements,
        })
        return context


@login_required
def student_index(request):
    """Redirect to dashboard"""
    return redirect('students:dashboard')

