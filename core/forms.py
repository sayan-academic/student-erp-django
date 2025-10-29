from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
# Import ALL your models from the app's models.py
from django.contrib.auth import get_user_model
from .models import *
from django.core.exceptions import ValidationError

User = get_user_model()

class StudentProfileForm(forms.ModelForm):
    """
    This form is used to CREATE a new Student profile.
    It adds a custom 'form-input' class to each field for styling.
    """
    class Meta:
        model = Student
        
        # List all fields the user needs to fill out
        # 'user' is excluded because we set it manually in the view
        fields = [
            'full_name', 'email', 'phone', 
            'gender', 'dob', 'semester', 
            'group', 'course'
        ]
        
        # Add widgets to make the form nicer (e.g., a date picker)
        widgets = {
            'dob': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-input'} # Add class here too
            ),
        }

    def __init__(self, *args, **kwargs):
        """
        Add the 'form-input' class to every field's widget
        """
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            # Get existing classes (if any, like from 'dob' widget)
            existing_classes = field.widget.attrs.get('class', '')
            
            # Add 'form-input' only if it's not already there
            if 'form-input' not in existing_classes:
                field.widget.attrs['class'] = f'{existing_classes} form-input'.strip()

#login form
class CustomAuthenticationForm(AuthenticationForm):
    
    username = forms.CharField(
        label='Registration No.',
        strip=False,
        widget=forms.TextInput(attrs={'autofocus': True, 'autocomplete': False})
    )

class HostelForm(forms.ModelForm):
    class Meta:
        model = Hostel
        fields = ['hostel', 'room_number', 'beds']

    def __init__(self, *args, student=None, **kwargs):
        super().__init__(*args, **kwargs) # Call the parent's __init__
        
        #have no idea what any of this means
        if student is None:
            # If we are editing an existing one, get student from instance
            if self.instance and self.instance.pk:
                student = self.instance.student
            else:
                # No student. We can't determine choices.
                self.fields['hostel_name'].choices = []
                return
            
        if student.gender == 'M':
            self.fields['hostel'].choices = Hostel.BH
        elif student.gender == 'F':
            self.fields['hostel'].choices = Hostel.GH
        else:
            # Handle other cases (e.g., gender not set)
            self.fields['hostel'].choices = [('', 'No hostels available')]

#signup form
class CustomUserCreationForm(forms.ModelForm):
    """
    Custom signup form.
    It takes registration_no, password, and password2.
    """
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500'})
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500'})
    )

    class Meta:
        model = User
        fields = ('registration_no',)
        widgets = {
            'registration_no': forms.TextInput(attrs={'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500'})
        }

    def clean_password2(self):
        # Check that the two password entries match
        password = self.cleaned_data.get("password")
        password2 = self.cleaned_data.get("password2")
        if password and password2 and password != password2:
            raise ValidationError("Passwords don't match")
        return password2

    def save(self, commit=True):
        # Save the User object with the hashed password
        user = super().save(commit=False)
        
        # --- THIS IS THE FIX ---
        # Set the 'username' field to the 'registration_no' to ensure it's unique
        user.username = self.cleaned_data["registration_no"]
        # ---------------------
        
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user

class LibraryForm(forms.ModelForm):
    # These lines make the date fields use the browser's native date picker
    borrow_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    return_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    class Meta:
        model = Library
        # We only list the fields the user should fill.
        # The 'student' will be added automatically in the view.
        fields = ['book_title', 'book_type', 'borrow_date', 'return_date']

class HolidayForm(forms.ModelForm):
    
    class Meta:
        model = Holiday
        # We only list the fields the user should fill.
        # The 'student' will be added automatically in the view.
        fields = ['leave_date', 'reason']
        
        # Add widgets for a better user experience
        widgets = {
            'leave_date': forms.DateInput(
                attrs={'type': 'date'} # This gives you a calendar picker
            ),
            'reason': forms.TextInput(
                attrs={'placeholder': 'Max 10 characters'}
            )
        }
        
        # Add nice labels
        labels = {
            'leave_date': 'Date of Leave',
            'reason': 'Reason for Leave',
        }

class FeedbackForm(forms.ModelForm):
    
    class Meta:
        model = Feedback
        
        # 'issue_type' is removed from this list
        fields = ['description']
        
        # Add widgets to make it look better
        widgets = {
            'description': forms.Textarea(
                attrs={
                    'placeholder': 'Share your feedback, suggestions, or concerns here...',
                    'rows': 5, # Make the text box 5 rows tall
                }
            )
        }
        
        # Remove the label for 'issue_type'
        labels = {
            'description': 'Your Feedback',
        }

class CurriculumForm(forms.ModelForm):
    
    class Meta:
        model = Curriculum
        # We only want the user to select the 'subject'
        fields = ['subject']
        
        labels = {
            'subject': 'Select Your Curriculum'
        }
        
    def __init__(self, *args, **kwargs):
        # This part just makes the dropdown have a nice 
        # "Select..." option as the first choice.
        super().__init__(*args, **kwargs)
        self.fields['subject'].empty_label = "Select a subject group..."

class ResultForm(forms.ModelForm):
    
    class Meta:
        model = Result
        # 'subjects_appeared' is removed, as it's now constant
        fields = ['semester', 'cgpa']
        
        labels = {
            'semester': 'Select Semester',
            'cgpa': 'CGPA Obtained (e.g., 8.75)',
        }
        
        widgets = {
            'cgpa': forms.NumberInput(
                attrs={
                    'placeholder': 'e.g., 8.75',
                    'step': '0.01',  # Allows decimal input
                    'min': '0.00',
                    'max': '10.00',
                }
            ),
        }

    def __init__(self, *args, student=None, **kwargs):
        """
        We need the 'student' to check which semesters are already filled.
        """
        super().__init__(*args, **kwargs)
        self.student = student
        
        # This adds the "Select..." line to the semester dropdown
        self.fields['semester'].empty_label = "Select a semester..."
        
        # --- This logic prevents entering the same semester twice ---
        if self.student:
            # Get a list of semesters the student has already submitted
            submitted_semesters = Result.objects.filter(
                student=self.student
            ).values_list('semester', flat=True)
            
            # Get the original full list of choices
            all_choices = list(Student.SemesterChoices.choices)
            
            # Filter the list to only show choices *not* in submitted_semesters
            available_choices = [
                (sem, label) for sem, label in all_choices 
                if sem not in submitted_semesters
            ]
            
            # Update the field's choices
            self.fields['semester'].choices = [('', 'Select a semester...')] + available_choices

    def clean_semester(self):
        """
        Adds a validation check to make sure the semester hasn't already
        been submitted.
        """
        semester = self.cleaned_data.get('semester')
        if self.student and Result.objects.filter(student=self.student, semester=semester).exists():
            raise forms.ValidationError("A result for this semester has already been submitted.")
        return semester
    
class FeesForm(forms.ModelForm):
    
    class Meta:
        model = Fees
        # These are the fields the user will fill in.
        # 'student' will be added automatically by the view.
        fields = ['semester', 'amount', 'status', 'payment_mode', 'payment_date']
        
        labels = {
            'semester': 'Select Semester',
            'amount': 'Amount Paid (e.g., 75000.00)',
            'status': 'Payment Status',
            'payment_mode': 'Payment Mode',
            'payment_date': 'Date of Payment',
        }
        
        widgets = {
            'amount': forms.NumberInput(
                attrs={
                    'placeholder': 'e.g., 75000.00',
                    'step': '0.01',  # Allows decimal input
                    'min': '0.00',
                }
            ),
            'payment_date': forms.DateInput(
                attrs={
                    'type': 'date' # Use the browser's date picker
                }
            ),
        }

    def __init__(self, *args, student=None, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.student = student
        
        # This adds the "Select..." line to the semester dropdown
        self.fields['semester'].empty_label = "Select a semester..."
        
        # --- This logic prevents entering the same semester twice ---
        if self.student:
            # Get a list of semesters the student has already submitted
            submitted_semesters = Fees.objects.filter(
                student=self.student
            ).values_list('semester', flat=True)
            
            # Get the original full list of choices
            # Note: We are using the choices from *your Fees model*
            all_choices = list(Fees.SemesterChoices.choices)
            
            # Filter the list to only show choices *not* in submitted_semesters
            available_choices = [
                (sem, label) for sem, label in all_choices 
                if sem not in submitted_semesters
            ]
            
            # Update the field's choices
            self.fields['semester'].choices = [('', 'Select a semester...')] + available_choices

    def clean_semester(self):
        
        semester = self.cleaned_data.get('semester')
        if self.student and Fees.objects.filter(student=self.student, semester=semester).exists():
            raise forms.ValidationError("A fee entry for this semester has already been submitted.")
        return semester
    
class AttendanceForm(forms.ModelForm):
    
    class Meta:
        model = Attendance
        # We need these three fields from the user
        fields = ['semester', 'total_classes', 'attended_classes']
        
        labels = {
            'semester': 'Select Semester',
            'total_classes': 'Total Classes Held',
            'attended_classes': 'Classes You Attended',
        }
        
        widgets = {
            'total_classes': forms.NumberInput(
                attrs={'placeholder': 'e.g., 40', 'min': '1', 'max': '48'}
            ),
            'attended_classes': forms.NumberInput(
                attrs={'placeholder': 'e.g., 35', 'min': '0', 'max': '48'}
            ),
        }

    def __init__(self, *args, student=None, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.student = student
        
        # This adds the "Select..." line to the semester dropdown
        self.fields['semester'].empty_label = "Select a semester..."
        
        # --- This logic prevents entering the same semester twice ---
        if self.student:
            # Get a list of semesters the student has already submitted
            submitted_semesters = Attendance.objects.filter(
                student=self.student
            ).values_list('semester', flat=True)
            
            # Get the original full list of choices
            all_choices = list(Student.SemesterChoices.choices) 
            
            # Filter the list to only show choices *not* in submitted_semesters
            available_choices = [
                (sem, label) for sem, label in all_choices 
                if sem not in submitted_semesters
            ]
            
            # Update the field's choices
            self.fields['semester'].choices = [('', 'Select a semester...')] + available_choices

    def clean_semester(self):
    
        semester = self.cleaned_data.get('semester')
        if self.student and Attendance.objects.filter(student=self.student, semester=semester).exists():
            raise forms.ValidationError("Attendance for this semester has already been submitted.")
        return semester

