"""
Faculty URL routing for web views
"""
from django.urls import path
from . import views

app_name = 'faculty'

urlpatterns = [
    # Main index redirect
    path('', views.faculty_index, name='index'),
    
    # Dashboard
    path('dashboard/', views.FacultyDashboardView.as_view(), name='dashboard'),
    
    # Attendance
    path('attendance/', views.AttendanceManagementView.as_view(), name='attendance'),
    
    # Assignments
    path('assignments/', views.AssignmentListView.as_view(), name='assignments'),
    path('assignments/new/', views.AssignmentCreateView.as_view(), name='assignment_create'),
    path('assignments/<int:pk>/edit/', views.AssignmentUpdateView.as_view(), name='assignment_update'),
    path('assignments/<int:pk>/delete/', views.AssignmentDeleteView.as_view(), name='assignment_delete'),
    path('assignments/<int:assignment_id>/submissions/', views.AssignmentSubmissionListView.as_view(), name='assignment_submissions'),
    path('submissions/<int:pk>/grade/', views.SubmissionGradeView.as_view(), name='submission_grade'),
    
    # Timetable
    path('timetable/', views.TimetableListView.as_view(), name='timetable'),
    path('timetable/new/', views.TimetableCreateView.as_view(), name='timetable_create'),
    path('timetable/<int:pk>/edit/', views.TimetableUpdateView.as_view(), name='timetable_update'),
    path('timetable/<int:pk>/delete/', views.TimetableDeleteView.as_view(), name='timetable_delete'),
    
    # Notices
    path('notices/', views.NoticeListView.as_view(), name='notices'),
    path('notices/new/', views.NoticeCreateView.as_view(), name='notice_create'),
    path('notices/<int:pk>/edit/', views.NoticeUpdateView.as_view(), name='notice_update'),
    path('notices/<int:pk>/delete/', views.NoticeDeleteView.as_view(), name='notice_delete'),
    
    # Study Material
    path('study-material/', views.StudyMaterialListView.as_view(), name='study_material'),
    path('study-material/new/', views.StudyMaterialCreateView.as_view(), name='study_material_create'),
    path('study-material/<int:pk>/edit/', views.StudyMaterialUpdateView.as_view(), name='study_material_update'),
    path('study-material/<int:pk>/delete/', views.StudyMaterialDeleteView.as_view(), name='study_material_delete'),
    
    # Students
    path('students/', views.StudentListView.as_view(), name='students'),
]

