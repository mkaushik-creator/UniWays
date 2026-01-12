"""
Placeholder authentication views.
Note: Full login/register backend is not implemented as per requirements.
Users should use Django admin for authentication or implement custom auth.
"""
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie


@ensure_csrf_cookie
def placeholder_login(request):
    """Placeholder login view - not fully implemented"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if username and password:
            # Try phone number first (custom User model uses phone as username)
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                # Check if user has student or faculty profile
                try:
                    from students.models import Student, Faculty
                    try:
                        student = Student.objects.get(user=user)
                        return redirect('students:dashboard')
                    except Student.DoesNotExist:
                        try:
                            faculty = Faculty.objects.get(user=user)
                            return redirect('faculty:dashboard')
                        except Faculty.DoesNotExist:
                            return redirect('/admin/')
                except:
                    return redirect('/admin/')
            else:
                messages.error(request, 'Invalid username/phone or password.')
        else:
            messages.error(request, 'Please provide both username/phone and password.')
    
    return render(request, 'students/placeholder_login.html', {
        'title': 'Login - UniWays'
    })


@ensure_csrf_cookie
def placeholder_register(request):
    """Registration view for both students and faculty"""
    if request.method == 'POST':
        user_type = request.POST.get('user_type')
        phone = request.POST.get('phone')
        email = request.POST.get('email', '')
        full_name = request.POST.get('full_name')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        # Validate passwords match
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'auth/register.html')
        
        if not all([phone, full_name, password]):
            messages.error(request, 'Please fill in all required fields.')
            return render(request, 'auth/register.html')
        
        from accounts.models import User
        from students.models import Student, Faculty
        
        try:
            # Create user
            user = User.objects.create_user(
                phone=phone,
                email=email,
                full_name=full_name,
                password=password
            )
            
            if user_type == 'student':
                # Create student profile
                student_id = request.POST.get('student_id')
                department = request.POST.get('department')
                year_of_study = request.POST.get('year_of_study', '1st Year')
                
                Student.objects.create(
                    user=user,
                    student_id=student_id,
                    department=department,
                    year_of_study=year_of_study
                )
                messages.success(request, 'Student account created successfully! Please login.')
                return redirect('login')
            
            elif user_type == 'faculty':
                # Create faculty profile
                faculty_id = request.POST.get('faculty_id')
                department = request.POST.get('department')
                office_room = request.POST.get('office_room', '')
                
                Faculty.objects.create(
                    user=user,
                    faculty_id=faculty_id,
                    department=department,
                    office_room=office_room
                )
                messages.success(request, 'Faculty account created successfully! Please login.')
                return redirect('login')
        
        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
    
    return render(request, 'auth/register.html')

