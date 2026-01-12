from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import (
    Student, Subject, Attendance, Assignment,
    AssignmentSubmission, Timetable, Notice, StudyMaterial
)
from .serializers import (
    StudentSerializer, SubjectSerializer, AttendanceSerializer,
    AssignmentSerializer, AssignmentSubmissionSerializer,
    TimetableSerializer, NoticeSerializer, StudyMaterialSerializer
)


class StudentViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for students"""
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current student profile"""
        student = get_object_or_404(Student, user=request.user)
        serializer = self.get_serializer(student)
        return Response(serializer.data)


class SubjectViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for subjects"""
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [permissions.IsAuthenticated]


class AttendanceViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for attendance"""
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter attendance by current student"""
        student = get_object_or_404(Student, user=self.request.user)
        return Attendance.objects.filter(student=student)

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get attendance summary"""
        student = get_object_or_404(Student, user=request.user)
        subjects = Subject.objects.filter(attendances__student=student).distinct()
        
        summary = []
        for subject in subjects:
            attendances = Attendance.objects.filter(student=student, subject=subject)
            total_classes = attendances.count()
            attended = attendances.filter(status__in=['present', 'late']).count()
            percentage = round((attended / total_classes) * 100, 2) if total_classes > 0 else 0
            
            summary.append({
                'subject': SubjectSerializer(subject).data,
                'total_classes': total_classes,
                'attended': attended,
                'percentage': percentage,
            })
        
        # Calculate overall attendance
        all_attendances = Attendance.objects.filter(student=student)
        if all_attendances.exists():
            total = all_attendances.count()
            present = all_attendances.filter(status__in=['present', 'late']).count()
            overall = round((present / total) * 100, 2) if total > 0 else 0
        else:
            overall = 0
        
        return Response({
            'overall_attendance': overall,
            'subject_wise': summary,
        })


class AssignmentViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for assignments"""
    serializer_class = AssignmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Assignment.objects.all().order_by('-due_date')

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        """Submit an assignment"""
        assignment = self.get_object()
        student = get_object_or_404(Student, user=request.user)
        
        submission_file = request.FILES.get('submission_file')
        if not submission_file:
            return Response(
                {'error': 'No file provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        submission, created = AssignmentSubmission.objects.get_or_create(
            assignment=assignment,
            student=student,
            defaults={
                'submission_file': submission_file,
                'status': 'submitted' if not assignment.is_overdue else 'late',
            }
        )
        
        if not created:
            submission.submission_file = submission_file
            submission.status = 'submitted' if not assignment.is_overdue else 'late'
            submission.save()
        
        serializer = AssignmentSubmissionSerializer(submission)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class AssignmentSubmissionViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for assignment submissions"""
    serializer_class = AssignmentSubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter submissions by current student"""
        student = get_object_or_404(Student, user=self.request.user)
        return AssignmentSubmission.objects.filter(student=student)


class TimetableViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for timetable"""
    serializer_class = TimetableSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        day = self.request.query_params.get('day', None)
        if day:
            return Timetable.objects.filter(day=day).order_by('start_time')
        return Timetable.objects.all().order_by('day', 'start_time')

    @action(detail=False, methods=['get'])
    def weekly(self, request):
        """Get weekly timetable"""
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        weekly_data = {}
        
        for day in days:
            timetable = Timetable.objects.filter(day=day).order_by('start_time')
            weekly_data[day] = TimetableSerializer(timetable, many=True).data
        
        return Response(weekly_data)


class NoticeViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for notices"""
    serializer_class = NoticeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Notice.objects.filter(is_active=True).order_by('-created_at')
        
        notice_type = self.request.query_params.get('type', None)
        if notice_type and notice_type != 'all':
            queryset = queryset.filter(notice_type=notice_type)
        
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(content__icontains=search)
            )
        
        return queryset


class StudyMaterialViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for study materials"""
    serializer_class = StudyMaterialSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        material_type = self.request.query_params.get('type', None)
        if material_type:
            if material_type == 'notes':
                return StudyMaterial.objects.filter(
                    material_type__in=['notes', 'slide', 'other']
                ).order_by('-uploaded_at')
            return StudyMaterial.objects.filter(material_type=material_type).order_by('-uploaded_at')
        
        return StudyMaterial.objects.all().order_by('-uploaded_at')

