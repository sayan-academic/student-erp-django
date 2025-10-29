from django.shortcuts import render

# Create your views here.
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.views import LoginView
from django.views.generic import View
from .forms import CustomUserCreationForm
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from .forms import *
from core.models import *
from django.contrib import messages

#for login
class CustomLoginView(LoginView):
    authentication_form = CustomAuthenticationForm
    template_name = 'login.html'
    # LOGIN_REDIRECT_URL will be set in settings.py (to 'dashboard')

    def dispatch(self, request, *args, **kwargs):
        # If user is already logged in, redirect to dashboard
        if request.user.is_authenticated:
            return redirect('core:homepage')
        return super().dispatch(request, *args, **kwargs)

#for signup
class SignUpView(View):
    
    template_name = 'signup.html'
    
    def get(self, request, *args, **kwargs):
        form = CustomUserCreationForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            # Create the CustomUser, but no Student profile yet.
            user = form.save()
            
            # Log the user in immediately
            login(request, user)
            
            # --- IMPORTANT ---
            # Redirect to the profile page to FORCE them
            # to create their Student profile.
            messages.success(request, 'Account created! Please complete your profile.')
            return redirect('core:profile') 
            
        return render(request, self.template_name, {'form': form})

@login_required
def custom_logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('core:login')

@login_required
def homepage(request):
    return render(request, 'homepage.html', {})

@login_required
def profile_view(request):
    """
    This view handles both CREATING and VIEWING a profile.
    It enforces the "one-time input" rule.
    """
    try:
        # 1. Try to get the profile that already exists
        profile = request.user.student_profile
        form = None # No form needed, profile exists
    except Student.DoesNotExist:
        # 2. Profile doesn't exist, this is a new user
        profile = None
        
    # 3. Handle the form submission (POST request)
    if request.method == 'POST':
        # 4. CRITICAL: Only allow POST if the profile does NOT exist
        if profile:
            messages.error(request, 'Profile details can only be submitted once.')
            return redirect('core:profile')

        # 5. Process the new profile form
        form = StudentProfileForm(request.POST)
        if form.is_valid():
            new_profile = form.save(commit=False)
            new_profile.user = request.user # Link to the logged-in user
            new_profile.save()
            messages.success(request, 'Profile created successfully!')
            return redirect('core:profile') # Redirect back to see the new profile
        else:
            messages.error(request, 'Please correct the errors below.')

    # 6. Handle the page load (GET request)
    else:
        if not profile:
            form = StudentProfileForm() # Show a blank form
        # If 'profile' exists, 'form' remains None

    # 7. Prepare context for the template
    context = {
        'profile': profile,  # This is the Student object (or None)
        'form': form,        # This is the StudentProfileForm (or None)
    }
    
    # Render a SINGLE template that handles both states
    return render(request, 'profile.html', context)

@login_required 
def hostel_view(request):
    
    try:
        student = request.user.student_profile 
    except Student.DoesNotExist:
        messages.error(request, "Your student profile could not be found.")
        return redirect('core:homepage') 

    hostel_instance = None
    try:
        hostel_instance = student.hostel 
    except Student.hostel.RelatedObjectDoesNotExist:
        pass 

    # 3. Handle the form submission (POST request)
    if request.method == 'POST':
        
        if hostel_instance:
            messages.error(request, "You have already submitted your hostel details.")
            return redirect('core:hostel') 

        # Initialize the form with submitted data AND the student
        form = HostelForm(request.POST, student=student)
        
       
        form.instance.student = student 

        if form.is_valid():
            form.save() 
            
            messages.success(request, "Your hostel details have been saved successfully!")
            return redirect('core:hostel') 
        else:
            # Form was invalid, render it with errors
            context = {
                'form': form,
                'student': student,
                'hostel': None 
            }
            return render(request, 'hostel.html', context)

    # 4. Handle the initial page load (GET request)
    context = {
        'student': student,
        'hostel': hostel_instance, 
        'form': None 
    }
    
    if not hostel_instance:
        context['form'] = HostelForm(student=student)

    return render(request, 'hostel.html', context)

@login_required
def library_view(request):
    
    # 1. Get the Student profile (needed for both GET and POST)
    try:
        student = request.user.student_profile 
    except Student.DoesNotExist:
        messages.error(request, "Your student profile could not be found.")
        return redirect('core:homepage') # Redirect to your homepage

    # 2. Get all existing library entries for this student
    # We use the related_name 'library' from the ForeignKey
    # This is needed for both GET and POST (to display the list)
    library_entries = student.library.all().order_by('-borrow_date') # Show newest first

    # 3. Handle the form submission (POST request)
    if request.method == 'POST':
        form = LibraryForm(request.POST)
        
        if form.is_valid():
            # Create the object, but don't save to DB yet
            new_entry = form.save(commit=False)
            # Assign the logged-in student
            new_entry.student = student
            # Now save to the database
            new_entry.save()
            
            messages.success(request, "New book entry saved successfully!")
            # Redirect back to this same view (this clears the form)
            return redirect('core:library') # <-- Use the URL name for this view
        else:
            # Form was invalid. We'll fall through to the render
            # at the bottom, but 'form' now contains the errors.
            pass
    
    else: # This is a GET request
        # Create a new, empty form
        form = LibraryForm()

    # 4. Handle the initial page load (GET) or an invalid POST
    context = {
        'student': student,
        'form': form, # This is either the empty form (GET) or the invalid form (POST)
        'library_entries': library_entries,
    }
    
    # We assume the template is in 'core/templates/core/library_view.html'
    # or 'templates/library_view.html' depending on your settings
    return render(request, 'library.html', context)

@login_required
def holiday_view(request):
    
    # 1. Get the Student profile (needed for both GET and POST)
    try:
        student = request.user.student_profile 
    except Student.DoesNotExist:
        messages.error(request, "Your student profile could not be found.")
        return redirect('core:homepage') # Redirect to your homepage

    # 2. Get all existing holiday entries for this student
    # We use the related_name 'holiday' from the ForeignKey. Show newest first.
    holiday_entries = student.holiday.all().order_by('-leave_date') 

    # 3. Handle the form submission (POST request)
    if request.method == 'POST':
        form = HolidayForm(request.POST)
        
        if form.is_valid():
            # Create the object, but don't save to DB yet
            new_entry = form.save(commit=False)
            # Assign the logged-in student
            new_entry.student = student
            # Now save to the database
            new_entry.save()
            
            messages.success(request, "Your holiday request has been saved.")
            # Redirect back to this same view (this clears the form and shows the new entry)
            return redirect('core:holiday') # <-- Use the URL name for this view
        else:
            # Form was invalid. We'll fall through to the render
            # at the bottom, but 'form' now contains the errors.
            pass
    
    else: # This is a GET request
        # Create a new, empty form
        form = HolidayForm()

    # 4. Handle the initial page load (GET) or an invalid POST
    context = {
        'student': student,
        'form': form, # This is either the empty form (GET) or the invalid form (POST)
        'holiday_entries': holiday_entries, # The list of past entries
    }
    
    # Make sure to create this 'holiday_view.html' template
    return render(request, 'holiday.html', context)


@login_required
def feedback_view(request):
    
    # 1. Get the Student profile (needed for both GET and POST)
    try:
        # Assumes 'student_profile' is the related_name
        student = request.user.student_profile 
    except Student.DoesNotExist:
        messages.error(request, "Your student profile could not be found.")
        return redirect('core:homepage') # Redirect to your homepage

    # 2. Get all existing feedback entries for this student
    # We use the related_name 'feedback'. Order by newest first.
    feedback_entries = student.feedback.all().order_by('-publish_date') 

    # 3. Handle the form submission (POST request)
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        
        if form.is_valid():
            # Create the object, but don't save to DB yet
            new_entry = form.save(commit=False)
            
            # Assign the logged-in student
            new_entry.student = student
            
            # The 'publish_date' will be set automatically by the model
            new_entry.save()
            
            messages.success(request, "Thank you! Your feedback has been submitted.")
            # Redirect back to this same view (clears the form and shows the new entry)
            return redirect('core:feedback') # <-- Use the URL name for this view
        else:
            # Form was invalid. We'll fall through to the render
            # at the bottom, but 'form' now contains the errors.
            pass
    
    else: # This is a GET request
        # Create a new, empty form
        form = FeedbackForm()

    # 4. Handle the initial page load (GET) or an invalid POST
    context = {
        'student': student,
        'form': form, # This is either the empty form (GET) or the invalid form (POST)
        'feedback_entries': feedback_entries, # The list of past entries
    }
    
    # Make sure to create this 'feedback_view.html' template
    return render(request, 'feedback.html', context)

@login_required
def curriculum_view(request):
    
    # 1. Get the Student profile for the currently logged-in user
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, "Your student profile could not be found.")
        return redirect('core:homepage') # Redirect to your homepage

    # 2. Check if this student already has an entry
    # We use .first() because it's a ForeignKey, but we only want one.
    # This efficiently gets the object or None.
    existing_entry = student.curriculum.first()

    # 3. Handle the form submission (POST request)
    if request.method == 'POST':
        
        # This is your "fill once" rule:
        # If an entry already exists, stop them from submitting another.
        if existing_entry:
            messages.error(request, "You have already submitted your curriculum details.")
            return redirect('core:curriculum') # Redirect back to this view

        # Initialize the form with submitted data
        form = CurriculumForm(request.POST)
        
        if form.is_valid():
            # The form is valid, save it.
            new_entry = form.save(commit=False)
            new_entry.student = student # Explicitly assign the logged-in student
            new_entry.save()
            
            messages.success(request, "Your curriculum details have been saved!")
            # Redirect back to this same view. This time, the GET request
            # will find the 'existing_entry' and show the details.
            return redirect('core:curriculum') 
        else:
            # Form was invalid. We need to re-render the page,
            # showing the form again *with the errors*.
            context = {
                'form': form,
                'student': student,
                'entry': None # Tell the template we are in "form mode"
            }
            return render(request, 'curriculum.html', context)

    # 4. Handle the initial page load (GET request)
    context = {
        'student': student,
        'entry': existing_entry, # This will be the object or None
        'form': None # Will be populated if entry is None
    }
    
    if not existing_entry:
        # If they don't have details, create an empty form to show them
        context['form'] = CurriculumForm()

    return render(request, 'curriculum.html', context)

@login_required
def result_view(request):
    
    # 1. Get the Student profile
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, "Your student profile could not be found.")
        return redirect('core:homepage') # Redirect to your homepage

    # 2. Handle the form submission (POST request)
    if request.method == 'POST':
        # Pass the student into the form for validation
        form = ResultForm(request.POST, student=student)
        
        if form.is_valid():
            new_entry = form.save(commit=False)
            new_entry.student = student # Assign the logged-in student
            
            # --- THIS IS THE NEW LOGIC ---
            # Automatically set the constant number of subjects
            new_entry.subjects_appeared = Result.SUBJECTS_PER_SEMESTER
            # ---------------------------
            
            new_entry.save()
            
            messages.success(request, f"Result for {new_entry.get_semester_display()} has been saved!")
            return redirect('core:result') 
        # If form is not valid, fall through to the GET logic

    # 3. Handle the initial page load (GET request)
    
    # Get all existing results for this student to display in the table
    all_results = student.results.all().order_by('semester')
    
    # Create an empty form, passing the student for validation
    form = ResultForm(student=student)
    
    context = {
        'student': student,
        'form': form,
        'all_results': all_results, # Pass the list of results to the template
    }
    
    return render(request, 'result.html', context)

@login_required
def fees_view(request):
    
    # 1. Get the Student profile
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, "Your student profile could not be found.")
        return redirect('core:homepage') # Redirect to your homepage

    # 2. Handle the form submission (POST request)
    if request.method == 'POST':
        # Pass the student into the form for validation
        form = FeesForm(request.POST, student=student)
        
        if form.is_valid():
            new_entry = form.save(commit=False)
            new_entry.student = student # Assign the logged-in student
            new_entry.save()
            
            messages.success(request, f"Fee entry for {new_entry.get_semester_display()} has been saved!")
            # Redirect back to this same view
            return redirect('core:fees') 
        # If form is NOT valid, it will fall through to the GET logic
        # and 'form' will contain the errors.

    # 3. Handle the initial page load (GET request)
    else:
        # This is a GET request, so create a blank form
        form = FeesForm(student=student)
    
    # Get all existing fee entries for this student to display in the table
    all_fees = student.fees.all().order_by('semester')
    
    context = {
        'student': student,
        'form': form, # This is either the blank form (GET) or invalid form (POST)
        'all_fees': all_fees, # Pass the list of fee entries to the template
    }
    
    return render(request, 'fees.html', context)

@login_required
def attendance_view(request):
    
    # 1. Get the Student profile
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, "Your student profile could not be found.")
        return redirect('core:homepage') # Redirect to your homepage

    # 2. Handle the form submission (POST request)
    if request.method == 'POST':
        # Pass the student into the form for validation
        form = AttendanceForm(request.POST, student=student)
        
        if form.is_valid():
            new_entry = form.save(commit=False)
            new_entry.student = student # Assign the logged-in student
            new_entry.save()
            
            messages.success(request, f"Attendance for {new_entry.get_semester_display()} has been saved!")
            # Redirect back to this same view
            return redirect('core:attendance') 
        # If form is NOT valid, it will fall through to the GET logic
        # and 'form' will contain the errors.

    # 3. Handle the initial page load (GET request)
    else:
        # This is a GET request, so create a blank form
        form = AttendanceForm(student=student)
    
    # Get all existing attendance entries for this student
    all_attendance = student.attendance.all().order_by('semester')
    
    context = {
        'student': student,
        'form': form, # This is either the blank form (GET) or invalid form (POST)
        'all_attendance': all_attendance,
    }
    
    return render(request, 'attendance.html', context)