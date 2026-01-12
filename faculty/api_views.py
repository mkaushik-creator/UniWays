"""
Faculty API viewsets with write permissions scoped to faculty ownership.
"""
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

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

from .serializers import (
    AssignmentSerializer,
    AssignmentSubmissionSerializer,
    AttendanceSerializer,
    FacultySerializer,
    NoticeSerializer,
    StudentSerializer,
    StudyMaterialSerializer,
    SubjectSerializer,
    TimetableSerializer,
)
from .utils import get_faculty_subjects, subject_belongs_to_faculty


class FacultyViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for faculty profile"""
    serializer_class = FacultySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get current faculty profile"""
        try:
            faculty = Faculty.objects.get(user=self.request.user)
            return Faculty.objects.filter(id=faculty.id)
        except Faculty.DoesNotExist:
            return Faculty.objects.none()

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current faculty profile"""
        faculty = get_object_or_404(Faculty, user=request.user)
        serializer = self.get_serializer(faculty)
        return Response(serializer.data)


class StudentListViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for viewing students (read-only for faculty)"""
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter students by department if faculty has department"""
        try:
            faculty = Faculty.objects.get(user=self.request.user)
            if faculty.department:
                # Use case-insensitive matching for department
                department = faculty.department.strip()
                return (
                    Student.objects.filter(department__iexact=department)
                    .select_related('user')
                    .order_by('user__full_name', 'student_id')
                )
        except Faculty.DoesNotExist:
            pass
        return Student.objects.all()


class SubjectViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for subjects assigned to the faculty"""

    serializer_class = SubjectSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        try:
            faculty = Faculty.objects.get(user=self.request.user)
            return get_faculty_subjects(faculty)
        except Faculty.DoesNotExist:
            return Subject.objects.none()


class AttendanceViewSet(viewsets.ModelViewSet):
    """API endpoint for attendance - full CRUD"""

    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get attendance records for subjects taught by faculty"""
        try:
            faculty = Faculty.objects.get(user=self.request.user)
            subjects = get_faculty_subjects(faculty)
            return Attendance.objects.filter(subject__in=subjects)
        except Faculty.DoesNotExist:
            return Attendance.objects.none()

    def perform_create(self, serializer):
        """Set marked_by when creating attendance"""
        faculty = get_object_or_404(Faculty, user=self.request.user)
        subject = serializer.validated_data.get('subject')
        if not subject_belongs_to_faculty(subject, faculty):
            raise PermissionDenied("You can only mark attendance for your subjects.")
        serializer.save(marked_by=faculty)

    @action(detail=False, methods=['get'])
    def by_subject(self, request):
        """Get attendance by subject"""
        subject_id = request.query_params.get('subject_id')
        if not subject_id:
            return Response(
                {'error': 'subject_id parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        faculty = get_object_or_404(Faculty, user=request.user)
        subject = get_object_or_404(Subject, id=subject_id)
        if not subject_belongs_to_faculty(subject, faculty):
            raise PermissionDenied("Subject not assigned to this faculty.")
        attendances = Attendance.objects.filter(subject=subject)
        serializer = self.get_serializer(attendances, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_date(self, request):
        """Get attendance by date"""
        date = request.query_params.get('date')
        if not date:
            return Response(
                {'error': 'date parameter required (YYYY-MM-DD)'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            faculty = get_object_or_404(Faculty, user=request.user)
            subjects = get_faculty_subjects(faculty)
            attendances = Attendance.objects.filter(date=date, subject__in=subjects)
            serializer = self.get_serializer(attendances, many=True)
            return Response(serializer.data)
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=False, methods=['post'])
    def bulk_mark(self, request):
        """Bulk mark attendance for multiple students"""
        date = request.data.get('date')
        subject_id = request.data.get('subject_id')
        attendance_data = request.data.get('attendance', [])  # List of {student_id, status, remarks}
        
        if not date or not subject_id:
            return Response(
                {'error': 'date and subject_id are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        subject = get_object_or_404(Subject, id=subject_id)
        faculty = get_object_or_404(Faculty, user=request.user)
        if not subject_belongs_to_faculty(subject, faculty):
            raise PermissionDenied("Subject not assigned to this faculty.")
        
        created_count = 0
        updated_count = 0
        
        for item in attendance_data:
            student_id = item.get('student_id')
            status_val = item.get('status', 'absent')
            remarks = item.get('remarks', '')
            
            if not student_id:
                continue
            
            student = get_object_or_404(Student, id=student_id)
            attendance, created = Attendance.objects.update_or_create(
                student=student,
                subject=subject,
                date=date,
                defaults={
                    'status': status_val,
                    'remarks': remarks,
                    'marked_by': faculty
                }
            )
            
            if created:
                created_count += 1
            else:
                updated_count += 1
        
        return Response({
            'message': f'Attendance marked: {created_count} created, {updated_count} updated',
            'created': created_count,
            'updated': updated_count
        })


class AssignmentViewSet(viewsets.ModelViewSet):
    """API endpoint for assignments - full CRUD"""

    serializer_class = AssignmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get assignments created by current faculty"""
        try:
            faculty = Faculty.objects.get(user=self.request.user)
            return Assignment.objects.filter(created_by=faculty).order_by('-due_date')
        except Faculty.DoesNotExist:
            return Assignment.objects.none()

    def perform_create(self, serializer):
        """Set created_by when creating assignment"""
        faculty = get_object_or_404(Faculty, user=self.request.user)
        subject = serializer.validated_data.get('subject')
        if not subject_belongs_to_faculty(subject, faculty):
            raise PermissionDenied("Subject not assigned to this faculty.")
        serializer.save(created_by=faculty)

    def perform_update(self, serializer):
        faculty = get_object_or_404(Faculty, user=self.request.user)
        subject = serializer.validated_data.get('subject')
        if subject and not subject_belongs_to_faculty(subject, faculty):
            raise PermissionDenied("Subject not assigned to this faculty.")
        serializer.save()

    @action(detail=True, methods=['get'])
    def submissions(self, request, pk=None):
        """Get all submissions for an assignment"""
        assignment = self.get_object()
        submissions = AssignmentSubmission.objects.filter(assignment=assignment)
        serializer = AssignmentSubmissionSerializer(submissions, many=True)
        return Response(serializer.data)


class AssignmentSubmissionViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for viewing and grading submissions"""
    serializer_class = AssignmentSubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get submissions for assignments created by faculty"""
        try:
            faculty = Faculty.objects.get(user=self.request.user)
            assignments = Assignment.objects.filter(created_by=faculty)
            return AssignmentSubmission.objects.filter(assignment__in=assignments)
        except Faculty.DoesNotExist:
            return AssignmentSubmission.objects.none()

    @action(detail=True, methods=['post', 'patch'])
    def grade(self, request, pk=None):
        """Grade an assignment submission"""
        submission = self.get_object()
        marks = request.data.get('marks')
        feedback = request.data.get('feedback', '')
        
        if marks is None:
            return Response(
                {'error': 'marks field is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            marks = float(marks)
            if marks < 0 or marks > submission.assignment.max_marks:
                return Response(
                    {'error': f'marks must be between 0 and {submission.assignment.max_marks}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except (ValueError, TypeError):
            return Response(
                {'error': 'marks must be a valid number'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        faculty = get_object_or_404(Faculty, user=request.user)
        submission.marks = marks
        submission.feedback = feedback
        submission.status = 'graded'
        submission.graded_by = faculty
        submission.graded_at = timezone.now()
        submission.save()
        
        serializer = self.get_serializer(submission)
        return Response(serializer.data)


class TimetableViewSet(viewsets.ModelViewSet):
    """API endpoint for timetable - full CRUD"""
    serializer_class = TimetableSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get timetable entries"""
        try:
            faculty = Faculty.objects.get(user=self.request.user)
            return Timetable.objects.filter(faculty=faculty).order_by('day', 'start_time')
        except Faculty.DoesNotExist:
            return Timetable.objects.none()

    @action(detail=False, methods=['get'])
    def weekly(self, request):
        """Get weekly timetable"""
        faculty = get_object_or_404(Faculty, user=request.user)
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        weekly_data = {}
        
        for day in days:
            timetable = Timetable.objects.filter(day=day, faculty=faculty).order_by('start_time')
            weekly_data[day] = TimetableSerializer(timetable, many=True).data
        
        return Response(weekly_data)

    @action(detail=False, methods=['get'])
    def my_classes(self, request):
        """Get timetable for current faculty"""
        try:
            faculty = Faculty.objects.get(user=request.user)
            timetable = Timetable.objects.filter(faculty=faculty).order_by('day', 'start_time')
            serializer = self.get_serializer(timetable, many=True)
            return Response(serializer.data)
        except Faculty.DoesNotExist:
            return Response([])


class NoticeViewSet(viewsets.ModelViewSet):
    """API endpoint for notices - full CRUD"""
    serializer_class = NoticeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get active notices and personal notices"""
        try:
            faculty = Faculty.objects.get(user=self.request.user)
            return Notice.objects.filter(
                Q(is_active=True) | Q(posted_by=faculty)
            ).order_by('-created_at')
        except Faculty.DoesNotExist:
            return Notice.objects.filter(is_active=True).order_by('-created_at')

    def perform_create(self, serializer):
        """Set posted_by when creating notice"""
        faculty = get_object_or_404(Faculty, user=self.request.user)
        serializer.save(posted_by=faculty)

    def perform_update(self, serializer):
        notice = self.get_object()
        faculty = get_object_or_404(Faculty, user=self.request.user)
        if notice.posted_by != faculty:
            raise PermissionDenied("You can only update notices you created.")
        serializer.save()

    def perform_destroy(self, instance):
        faculty = get_object_or_404(Faculty, user=self.request.user)
        if instance.posted_by != faculty:
            raise PermissionDenied("You can only delete notices you created.")
        instance.delete()

    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        """Toggle notice active status"""
        notice = self.get_object()
        notice.is_active = not notice.is_active
        notice.save()
        serializer = self.get_serializer(notice)
        return Response(serializer.data)


class StudyMaterialViewSet(viewsets.ModelViewSet):
    """API endpoint for study materials - full CRUD"""
    serializer_class = StudyMaterialSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get study materials uploaded by current faculty"""
        try:
            faculty = Faculty.objects.get(user=self.request.user)
            return StudyMaterial.objects.filter(uploaded_by=faculty).order_by('-uploaded_at')
        except Faculty.DoesNotExist:
            return StudyMaterial.objects.none()

    def perform_create(self, serializer):
        """Set uploaded_by when creating study material"""
        faculty = get_object_or_404(Faculty, user=self.request.user)
        subject = serializer.validated_data.get('subject')
        if not subject_belongs_to_faculty(subject, faculty):
            raise PermissionDenied("Subject not assigned to this faculty.")
        serializer.save(uploaded_by=faculty)

    def perform_update(self, serializer):
        instance = self.get_object()
        faculty = get_object_or_404(Faculty, user=self.request.user)
        if instance.uploaded_by != faculty:
            raise PermissionDenied("You can only update your study materials.")
        subject = serializer.validated_data.get('subject')
        if subject and not subject_belongs_to_faculty(subject, faculty):
            raise PermissionDenied("Subject not assigned to this faculty.")
        serializer.save()

    def perform_destroy(self, instance):
        faculty = get_object_or_404(Faculty, user=self.request.user)
        if instance.uploaded_by != faculty:
            raise PermissionDenied("You can only delete your study materials.")
        instance.delete()

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get study materials by type"""
        material_type = request.query_params.get('type')
        if not material_type:
            return Response(
                {'error': 'type parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            faculty = Faculty.objects.get(user=request.user)
            materials = StudyMaterial.objects.filter(
                uploaded_by=faculty,
                material_type=material_type
            ).order_by('-uploaded_at')
            serializer = self.get_serializer(materials, many=True)
            return Response(serializer.data)
        except Faculty.DoesNotExist:
            return Response([])

