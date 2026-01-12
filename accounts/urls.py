from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Registration endpoints
    path('register/student/', views.student_register, name='student_register'),
    path('register/faculty/', views.faculty_register, name='faculty_register'),
    
    # Login endpoints
    path('login/student/', views.student_login, name='student_login'),
    path('login/faculty/', views.faculty_login, name='faculty_login'),
    
    # Profile endpoints
    path('profile/student/', views.student_profile, name='student_profile'),
    path('profile/faculty/', views.faculty_profile, name='faculty_profile'),
    
    # Logout endpoint
    path('logout/', views.logout, name='logout'),
]

