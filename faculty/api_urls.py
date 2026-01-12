"""
Faculty API URL routing
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import api_views

router = DefaultRouter()
router.register(r'faculty', api_views.FacultyViewSet, basename='faculty')
router.register(r'students', api_views.StudentListViewSet, basename='student-list')
router.register(r'subjects', api_views.SubjectViewSet, basename='subject')
router.register(r'attendance', api_views.AttendanceViewSet, basename='attendance')
router.register(r'assignments', api_views.AssignmentViewSet, basename='assignment')
router.register(r'submissions', api_views.AssignmentSubmissionViewSet, basename='submission')
router.register(r'timetable', api_views.TimetableViewSet, basename='timetable')
router.register(r'notices', api_views.NoticeViewSet, basename='notice')
router.register(r'study-materials', api_views.StudyMaterialViewSet, basename='studymaterial')

urlpatterns = [
    path('', include(router.urls)),
]

