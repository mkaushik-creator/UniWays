"""
Custom Admin Site Configuration
Overrides default admin login redirect to send students/faculty to their dashboards
"""
from django.contrib import admin
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.contrib.auth.views import LoginView
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect


class CustomAdminLoginView(LoginView):
    """Custom admin login view that redirects students/faculty to their dashboards"""
    template_name = 'admin/login.html'
    redirect_field_name = REDIRECT_FIELD_NAME
    
    def form_valid(self, form):
        """Override form_valid to handle custom redirects"""
        # Authenticate the user first
        from django.contrib.auth import login
        user = form.get_user()
        login(self.request, user)
        
        # After successful login, check user type and redirect accordingly
        # Check if user is a student
        try:
            from students.models import Student
            student = Student.objects.get(user=user)
            # Redirect to student dashboard
            return HttpResponseRedirect(reverse('students:dashboard'))
        except Student.DoesNotExist:
            pass
        
        # Check if user is a faculty
        try:
            from students.models import Faculty
            faculty = Faculty.objects.get(user=user)
            # Redirect to faculty dashboard
            return HttpResponseRedirect(reverse('faculty:dashboard'))
        except Faculty.DoesNotExist:
            pass
        
        # If user is staff/superuser but not student/faculty, redirect to admin
        redirect_to = self.request.POST.get(
            self.redirect_field_name,
            self.request.GET.get(self.redirect_field_name, '')
        )
        if redirect_to:
            return HttpResponseRedirect(redirect_to)
        return HttpResponseRedirect(reverse('admin:index'))

