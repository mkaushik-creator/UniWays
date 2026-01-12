from django import forms
from students.models import (
    Subject,
    Assignment,
    StudyMaterial,
    Notice,
    Student,
    Attendance,
    Timetable,
)

from .utils import get_faculty_subjects


class FacultySubjectFormMixin:
    """Helper mixin to limit subject choices to the current faculty."""

    def __init__(self, *args, faculty=None, **kwargs):
        super().__init__(*args, **kwargs)
        subject_field = self.fields.get('subject')
        if subject_field is not None:
            if faculty:
                subject_field.queryset = get_faculty_subjects(faculty)
            else:
                subject_field.queryset = Subject.objects.none()


class AssignmentForm(FacultySubjectFormMixin, forms.ModelForm):
    due_date = forms.DateTimeField(
        widget=forms.DateTimeInput(
            attrs={'type': 'datetime-local'},
            format='%Y-%m-%dT%H:%M',
        ),
        input_formats=['%Y-%m-%dT%H:%M'],
    )

    class Meta:
        model = Assignment
        fields = [
            'title',
            'description',
            'subject',
            'due_date',
            'max_marks',
            'assignment_file',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class StudyMaterialForm(FacultySubjectFormMixin, forms.ModelForm):
    class Meta:
        model = StudyMaterial
        fields = [
            'title',
            'description',
            'subject',
            'material_type',
            'file',
            'video_url',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class NoticeForm(forms.ModelForm):
    class Meta:
        model = Notice
        fields = [
            'title',
            'content',
            'notice_type',
            'priority',
            'attachment',
            'is_active',
        ]
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
        }
    
    def __init__(self, *args, faculty=None, **kwargs):
        # Accept faculty parameter but don't use it (for compatibility with FacultyFormViewMixin)
        super().__init__(*args, **kwargs)


class AttendanceForm(FacultySubjectFormMixin, forms.ModelForm):
    date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        input_formats=['%Y-%m-%d'],
    )

    class Meta:
        model = Attendance
        fields = [
            'subject',
            'student',
            'date',
            'status',
            'remarks',
        ]
        widgets = {
            'remarks': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, faculty=None, subject_id=None, **kwargs):
        super().__init__(*args, faculty=faculty, **kwargs)
        students = Student.objects.all()

        if subject_id:
            subject = Subject.objects.filter(pk=subject_id).first()
            if subject:
                students = students.filter(department=subject.department)
        elif faculty and faculty.department:
            students = students.filter(department=faculty.department)

        self.fields['student'].queryset = students.order_by('user__full_name')
        self.fields['subject'].empty_label = 'Select Subject'
        self.fields['student'].empty_label = 'Select Student'


class TimetableForm(forms.ModelForm):
    subject_name = forms.CharField(
        label='Subject',
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'e.g., Mathematics, Computer Science'}),
        help_text='Enter the subject name'
    )
    start_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
    )
    end_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
    )

    class Meta:
        model = Timetable
        fields = [
            'day',
            'start_time',
            'end_time',
            'room',
            'year',
        ]
        widgets = {
            'day': forms.Select(choices=Timetable.DAY_CHOICES),
            'room': forms.TextInput(attrs={'placeholder': 'e.g., Room 101, Lab 302'}),
            'year': forms.TextInput(attrs={'placeholder': 'e.g., 1st Year, 2nd Year, 3rd Year'}),
        }

    def __init__(self, *args, faculty=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.faculty = faculty
        # If editing, populate subject_name with existing subject
        if self.instance and self.instance.pk and self.instance.subject:
            self.fields['subject_name'].initial = self.instance.subject.name

    def clean_subject_name(self):
        subject_name = self.cleaned_data.get('subject_name', '').strip()
        if not subject_name:
            raise forms.ValidationError('Subject name is required.')
        return subject_name

    def save(self, commit=True):
        timetable = super().save(commit=False)
        # Get or create subject from the subject_name
        subject_name = self.cleaned_data['subject_name']
        
        # Try to find existing subject by name (case-insensitive)
        subject = Subject.objects.filter(name__iexact=subject_name).first()
        
        # If not found, create a new subject
        if not subject:
            # Get department from faculty if available
            department = ''
            if self.faculty and self.faculty.department:
                department = self.faculty.department
            else:
                department = 'General'
            
            # Create subject with a simple code
            subject_code = subject_name.upper().replace(' ', '_')[:10]
            # Ensure code is unique
            counter = 1
            original_code = subject_code
            while Subject.objects.filter(code=subject_code).exists():
                subject_code = f"{original_code}{counter}"
                counter += 1
            
            subject = Subject.objects.create(
                name=subject_name,
                code=subject_code,
                department=department,
                credits=3  # Default credits
            )
        
        timetable.subject = subject
        if commit:
            timetable.save()
        return timetable
