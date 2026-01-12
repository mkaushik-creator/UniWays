"""
Faculty views - Complete web interface for faculty dashboard
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import (
    CreateView,
    DeleteView,
    ListView,
    TemplateView,
    UpdateView,
)

from students.models import (
    Assignment,
    AssignmentSubmission,
    Attendance,
    Faculty,
    Notice,
    Student,
    StudyMaterial,
    Subject,
    Timetable,
)

from .forms import AttendanceForm, AssignmentForm, NoticeForm, StudyMaterialForm, TimetableForm
from .utils import get_faculty_subjects, subject_belongs_to_faculty


class FacultyAccessMixin(LoginRequiredMixin):
    """Ensure the current user is a faculty member."""

    def dispatch(self, request, *args, **kwargs):
        if not hasattr(request.user, 'faculty'):
            raise PermissionDenied("Faculty access only.")
        return super().dispatch(request, *args, **kwargs)

    def get_faculty(self):
        if not hasattr(self.request, '_faculty_profile'):
            self.request._faculty_profile = get_object_or_404(
                Faculty, user=self.request.user
            )
        return self.request._faculty_profile

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        faculty = self.get_faculty()
        context.setdefault('faculty', faculty)
        context.setdefault('faculty_subjects', get_faculty_subjects(faculty))
        return context


class FacultyFormViewMixin(FacultyAccessMixin):
    """Inject faculty instance into form kwargs."""

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['faculty'] = self.get_faculty()
        return kwargs


class FacultyDashboardView(FacultyAccessMixin, ListView):
    """Faculty Dashboard - Main landing page"""

    template_name = 'faculty/dashboard.html'
    context_object_name = 'recent_notices'

    def get_queryset(self):
        faculty = self.get_faculty()
        return (
            Notice.objects.filter(posted_by=faculty, is_active=True)
            .order_by('-created_at')
            [:5]
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        faculty = self.get_faculty()
        subjects = get_faculty_subjects(faculty)

        context.update(
            {
                'total_subjects': subjects.count(),
                'total_assignments': Assignment.objects.filter(
                    created_by=faculty
                ).count(),
                'pending_submissions': AssignmentSubmission.objects.filter(
                    assignment__created_by=faculty, status='submitted'
                ).count(),
                'materials_count': StudyMaterial.objects.filter(
                    uploaded_by=faculty
                ).count(),
                'notice_count': Notice.objects.filter(posted_by=faculty).count(),
                'dashboard_cards': [
                    {
                        'title': 'Attendance',
                        'description': 'Mark daily attendance and review trends.',
                        'url_name': 'faculty:attendance',
                    },
                    {
                        'title': 'Assignments',
                        'description': 'Create, edit, and review submissions.',
                        'url_name': 'faculty:assignments',
                    },
                    {
                        'title': 'Study Material',
                        'description': 'Share notes, slides, and lecture videos.',
                        'url_name': 'faculty:study_material',
                    },
                    {
                        'title': 'Notices',
                        'description': 'Post announcements for your classes.',
                        'url_name': 'faculty:notices',
                    },
                ],
            }
        )
        return context


class AttendanceManagementView(FacultyFormViewMixin, TemplateView):
    """Faculty Attendance Management"""

    template_name = 'faculty/attendance.html'

    def get_subject_filter(self):
        subject_id = self.request.GET.get('subject') or self.request.POST.get('subject')
        subjects = get_faculty_subjects(self.get_faculty())
        if subject_id:
            return subjects.filter(pk=subject_id).first()
        return None

    def get_form(self):
        subject_filter = self.request.GET.get('subject') or self.request.POST.get('subject')
        kwargs = {
            'faculty': self.get_faculty(),
            'subject_id': subject_filter,
        }
        if self.request.method == 'POST':
            kwargs['data'] = self.request.POST
        else:
            initial = {'date': timezone.now().date()}
            if subject_filter:
                initial['subject'] = subject_filter
            kwargs['initial'] = initial
        return AttendanceForm(**kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        faculty = self.get_faculty()
        subjects = get_faculty_subjects(faculty)
        selected_subject = self.get_subject_filter()

        attendance_qs = Attendance.objects.filter(subject__in=subjects).select_related(
            'student__user', 'subject'
        )
        if selected_subject:
            attendance_qs = attendance_qs.filter(subject=selected_subject)

        # Get students from faculty's department and group by year
        students = Student.objects.all()
        if faculty.department:
            department = faculty.department.strip()
            students = students.filter(department__iexact=department)
        
        # Group students by year
        students_by_year = {}
        for student in students.select_related('user').order_by('year_of_study', 'user__full_name'):
            year = student.year_of_study
            if year not in students_by_year:
                students_by_year[year] = []
            students_by_year[year].append(student)

        context.update(
            {
                'subjects': subjects,
                'selected_subject': selected_subject,
                'recent_attendance': attendance_qs.order_by('-date', '-id')[:50],
                'attendance_form': kwargs.get('attendance_form') or self.get_form(),
                'students_by_year': students_by_year,
            }
        )
        return context

    def post(self, request, *args, **kwargs):
        faculty = self.get_faculty()
        subject_id = request.POST.get('subject')
        date = request.POST.get('date')
        
        if not subject_id or not date:
            messages.error(request, 'Subject and date are required.')
            return redirect('faculty:attendance')
        
        subject = Subject.objects.filter(pk=subject_id).first()
        if not subject or not subject_belongs_to_faculty(subject, faculty):
            raise PermissionDenied("You can only mark attendance for your subjects.")
        
        # Get all students from the department
        students = Student.objects.all()
        if faculty.department:
            department = faculty.department.strip()
            students = students.filter(department__iexact=department)
        
        # Process attendance for each student
        attendance_count = 0
        for student in students:
            student_attendance = request.POST.get(f'student_{student.id}', '')
            if student_attendance in ['present', 'absent']:
                attendance, created = Attendance.objects.update_or_create(
                    student=student,
                    subject=subject,
                    date=date,
                    defaults={
                        'status': student_attendance,
                        'marked_by': faculty,
                    },
                )
                attendance_count += 1
        
        if attendance_count > 0:
            messages.success(
                request,
                f"Attendance marked for {attendance_count} student(s) on {date}.",
            )
        else:
            messages.warning(request, 'No attendance was marked. Please select present/absent for at least one student.')
        
        redirect_url = reverse('faculty:attendance')
        if subject:
            redirect_url += f'?subject={subject.pk}'
        return redirect(redirect_url)


class AssignmentListView(FacultyAccessMixin, ListView):
    """Faculty Assignments Management"""

    template_name = 'faculty/assignments.html'
    context_object_name = 'assignments'

    def get_queryset(self):
        faculty = self.get_faculty()
        return (
            Assignment.objects.filter(created_by=faculty)
            .select_related('subject')
            .order_by('-due_date')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        assignments = context['assignments']
        assignment_data = []
        for assignment in assignments:
            submissions = AssignmentSubmission.objects.filter(assignment=assignment)
            assignment_data.append(
                {
                    'assignment': assignment,
                    'total_submissions': submissions.count(),
                    'graded': submissions.filter(status='graded').count(),
                    'pending': submissions.filter(status='submitted').count(),
                }
            )
        context['assignment_data'] = assignment_data
        return context


class AssignmentCreateView(FacultyFormViewMixin, CreateView):
    model = Assignment
    form_class = AssignmentForm
    template_name = 'faculty/assignment_form.html'
    success_url = reverse_lazy('faculty:assignments')

    def form_valid(self, form):
        assignment = form.save(commit=False)
        assignment.created_by = self.get_faculty()
        assignment.save()
        messages.success(self.request, "Assignment created successfully.")
        return redirect(self.success_url)


class AssignmentUpdateView(FacultyFormViewMixin, UpdateView):
    model = Assignment
    form_class = AssignmentForm
    template_name = 'faculty/assignment_form.html'
    success_url = reverse_lazy('faculty:assignments')

    def get_queryset(self):
        return Assignment.objects.filter(created_by=self.get_faculty())

    def form_valid(self, form):
        messages.success(self.request, "Assignment updated successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('faculty:assignments')


class AssignmentDeleteView(FacultyAccessMixin, DeleteView):
    model = Assignment
    template_name = 'faculty/confirm_delete.html'
    success_url = reverse_lazy('faculty:assignments')

    def get_queryset(self):
        return Assignment.objects.filter(created_by=self.get_faculty())

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        messages.success(request, f"Assignment '{self.object.title}' deleted.")
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url'] = reverse('faculty:assignments')
        return context


class AssignmentSubmissionListView(FacultyAccessMixin, ListView):
    """View all submissions for a specific assignment"""
    template_name = 'faculty/assignment_submissions.html'
    context_object_name = 'submissions'

    def get_queryset(self):
        assignment_id = self.kwargs.get('assignment_id')
        faculty = self.get_faculty()
        
        # Get assignment and verify it belongs to this faculty
        assignment = get_object_or_404(
            Assignment,
            id=assignment_id,
            created_by=faculty
        )
        
        return (
            AssignmentSubmission.objects.filter(assignment=assignment)
            .select_related('student__user', 'graded_by__user')
            .order_by('-submitted_at')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        assignment_id = self.kwargs.get('assignment_id')
        faculty = self.get_faculty()
        
        assignment = get_object_or_404(
            Assignment,
            id=assignment_id,
            created_by=faculty
        )
        
        submissions = context['submissions']
        context['assignment'] = assignment
        context['total_submissions'] = submissions.count()
        context['graded_count'] = submissions.filter(status='graded').count()
        context['pending_count'] = submissions.filter(status='submitted').count()
        
        return context


class SubmissionGradeView(FacultyAccessMixin, UpdateView):
    """Grade an assignment submission"""
    model = AssignmentSubmission
    template_name = 'faculty/submission_grade.html'
    fields = ['marks', 'feedback']
    
    def get_queryset(self):
        faculty = self.get_faculty()
        assignments = Assignment.objects.filter(created_by=faculty)
        return AssignmentSubmission.objects.filter(assignment__in=assignments)
    
    def get_success_url(self):
        return reverse('faculty:assignment_submissions', kwargs={'assignment_id': self.object.assignment.id})
    
    def form_valid(self, form):
        submission = form.save(commit=False)
        submission.status = 'graded'
        submission.graded_by = self.get_faculty()
        submission.graded_at = timezone.now()
        submission.save()
        messages.success(self.request, f"Submission graded successfully. Marks: {submission.marks}/{submission.assignment.max_marks}")
        return redirect(self.get_success_url())
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['submission'] = self.object
        context['assignment'] = self.object.assignment
        return context


class StudyMaterialListView(FacultyAccessMixin, ListView):
    """Faculty Study Material Management"""

    template_name = 'faculty/study-material.html'
    context_object_name = 'materials'

    def get_queryset(self):
        faculty = self.get_faculty()
        return (
            StudyMaterial.objects.filter(uploaded_by=faculty)
            .select_related('subject')
            .order_by('-uploaded_at')
        )


class StudyMaterialCreateView(FacultyFormViewMixin, CreateView):
    model = StudyMaterial
    form_class = StudyMaterialForm
    template_name = 'faculty/study_material_form.html'
    success_url = reverse_lazy('faculty:study_material')

    def form_valid(self, form):
        material = form.save(commit=False)
        material.uploaded_by = self.get_faculty()
        material.save()
        messages.success(self.request, "Study material uploaded successfully.")
        return redirect(self.success_url)


class StudyMaterialUpdateView(FacultyFormViewMixin, UpdateView):
    model = StudyMaterial
    form_class = StudyMaterialForm
    template_name = 'faculty/study_material_form.html'
    success_url = reverse_lazy('faculty:study_material')

    def get_queryset(self):
        return StudyMaterial.objects.filter(uploaded_by=self.get_faculty())

    def form_valid(self, form):
        messages.success(self.request, "Study material updated successfully.")
        return super().form_valid(form)


class StudyMaterialDeleteView(FacultyAccessMixin, DeleteView):
    model = StudyMaterial
    template_name = 'faculty/confirm_delete.html'
    success_url = reverse_lazy('faculty:study_material')

    def get_queryset(self):
        return StudyMaterial.objects.filter(uploaded_by=self.get_faculty())

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        messages.success(request, f"Study material '{self.object.title}' removed.")
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url'] = reverse('faculty:study_material')
        return context


class NoticeListView(FacultyAccessMixin, ListView):
    """Faculty Notices Management"""

    template_name = 'faculty/notices.html'
    context_object_name = 'personal_notices'

    def get_queryset(self):
        faculty = self.get_faculty()
        return Notice.objects.filter(posted_by=faculty).order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['global_notices'] = Notice.objects.filter(
            posted_by__isnull=True, is_active=True
        ).order_by('-created_at')[:5]
        return context


class NoticeCreateView(FacultyFormViewMixin, CreateView):
    model = Notice
    form_class = NoticeForm
    template_name = 'faculty/notice_form.html'
    success_url = reverse_lazy('faculty:notices')

    def form_valid(self, form):
        notice = form.save(commit=False)
        notice.posted_by = self.get_faculty()
        notice.save()
        messages.success(self.request, "Notice posted successfully.")
        return redirect(self.success_url)


class NoticeUpdateView(FacultyFormViewMixin, UpdateView):
    model = Notice
    form_class = NoticeForm
    template_name = 'faculty/notice_form.html'
    success_url = reverse_lazy('faculty:notices')

    def get_queryset(self):
        return Notice.objects.filter(posted_by=self.get_faculty())

    def form_valid(self, form):
        messages.success(self.request, "Notice updated successfully.")
        return super().form_valid(form)


class NoticeDeleteView(FacultyAccessMixin, DeleteView):
    model = Notice
    template_name = 'faculty/confirm_delete.html'
    success_url = reverse_lazy('faculty:notices')

    def get_queryset(self):
        return Notice.objects.filter(posted_by=self.get_faculty())

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        messages.success(request, f"Notice '{self.object.title}' removed.")
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url'] = reverse('faculty:notices')
        return context


class TimetableListView(FacultyAccessMixin, ListView):
    """Faculty Timetable"""

    template_name = 'faculty/timetable.html'
    context_object_name = 'timetable'

    def get_queryset(self):
        faculty = self.get_faculty()
        return Timetable.objects.filter(faculty=faculty).order_by('day', 'start_time')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        faculty = self.get_faculty()
        timetable_entries = Timetable.objects.filter(faculty=faculty).order_by('day', 'start_time')
        
        # Group entries by day
        DAY_ORDER = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        DAY_DISPLAY = {
            'monday': 'Monday',
            'tuesday': 'Tuesday',
            'wednesday': 'Wednesday',
            'thursday': 'Thursday',
            'friday': 'Friday',
            'saturday': 'Saturday',
            'sunday': 'Sunday',
        }
        
        grouped_timetable = {}
        for entry in timetable_entries:
            day = entry.day
            if day not in grouped_timetable:
                grouped_timetable[day] = []
            grouped_timetable[day].append(entry)
        
        # Create ordered list of days with their entries
        ordered_days = []
        for day in DAY_ORDER:
            if day in grouped_timetable:
                ordered_days.append({
                    'day': day,
                    'display': DAY_DISPLAY[day],
                    'entries': grouped_timetable[day]
                })
        
        context['grouped_timetable'] = ordered_days
        context['days'] = DAY_ORDER
        return context


class TimetableCreateView(FacultyFormViewMixin, CreateView):
    """Create new timetable entry for faculty"""
    model = Timetable
    form_class = TimetableForm
    template_name = 'faculty/timetable_form.html'
    success_url = reverse_lazy('faculty:timetable')

    def form_valid(self, form):
        timetable = form.save(commit=False)
        timetable.faculty = self.get_faculty()
        timetable.save()
        messages.success(self.request, "Timetable entry created successfully.")
        return redirect(self.success_url)


class TimetableUpdateView(FacultyFormViewMixin, UpdateView):
    """Update timetable entry"""
    model = Timetable
    form_class = TimetableForm
    template_name = 'faculty/timetable_form.html'
    success_url = reverse_lazy('faculty:timetable')

    def get_queryset(self):
        return Timetable.objects.filter(faculty=self.get_faculty())

    def form_valid(self, form):
        messages.success(self.request, "Timetable entry updated successfully.")
        return super().form_valid(form)


class TimetableDeleteView(FacultyAccessMixin, DeleteView):
    """Delete timetable entry"""
    model = Timetable
    template_name = 'faculty/confirm_delete.html'
    success_url = reverse_lazy('faculty:timetable')

    def get_queryset(self):
        return Timetable.objects.filter(faculty=self.get_faculty())

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        messages.success(request, f"Timetable entry deleted successfully.")
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url'] = reverse('faculty:timetable')
        return context


class StudentListView(FacultyAccessMixin, ListView):
    """Faculty - View Students"""

    template_name = 'faculty/students.html'
    context_object_name = 'students'

    def get_queryset(self):
        faculty = self.get_faculty()
        if faculty.department:
            # Use case-insensitive matching for department
            # Also strip whitespace to handle any spacing differences
            department = faculty.department.strip()
            return (
                Student.objects.filter(
                    department__iexact=department
                )
                .select_related('user')
                .order_by('user__full_name', 'student_id')
            )
        return Student.objects.none()


@login_required
def faculty_index(request):
    """Redirect to faculty dashboard"""
    if not hasattr(request.user, 'faculty'):
        raise PermissionDenied("Faculty access only.")
    return redirect('faculty:dashboard')
