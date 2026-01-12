from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    # Main index redirect
    path('', views.student_index, name='index'),
    path('student/', views.student_index, name='index'),
    
    # Dashboard
    path('student/dashboard/', views.StudentDashboardView.as_view(), name='dashboard'),
    
    # Attendance
    path('student/attendance/', views.AttendanceListView.as_view(), name='attendance'),
    
    # Assignments
    path('student/assignments/', views.AssignmentListView.as_view(), name='assignments'),
    path('student/assignments/<int:assignment_id>/submit/', views.submit_assignment, name='submit_assignment'),
    
    # Timetable
    path('student/timetable/', views.TimetableListView.as_view(), name='timetable'),
    path('student/timetable/add/', views.TimetableCreateView.as_view(), name='timetable_add'),
    path('student/timetable/<int:pk>/edit/', views.TimetableUpdateView.as_view(), name='timetable_edit'),
    path('student/timetable/<int:pk>/delete/', views.TimetableDeleteView.as_view(), name='timetable_delete'),
    
    # Notices
    path('student/notices/', views.NoticeListView.as_view(), name='notices'),
    
    # Study Material
    path('student/study-material/', views.StudyMaterialListView.as_view(), name='study_material'),
    path('student/notes/', views.NotesListView.as_view(), name='notes'),
    path('student/lecture-video/', views.LectureVideoListView.as_view(), name='lecture_video'),
    
    # Profile
    path('student/profile/', views.ProfileView.as_view(), name='profile'),
]

