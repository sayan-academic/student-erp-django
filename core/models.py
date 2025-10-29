from django.db import models

## added
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.models import AbstractUser
import datetime
from phonenumber_field.modelfields import PhoneNumberField 
from django.core.validators import MaxValueValidator, MinValueValidator
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError

#user for logging in
class CustomUser(AbstractUser):
    registration_no = models.CharField(max_length=50, unique=True, verbose_name="Registration Number")
    
    USERNAME_FIELD = 'registration_no'
    
    REQUIRED_FIELDS = ['username', 'email'] 

    def __str__(self):
        return self.registration_no

# Create your models here.
class Student(models.Model):
    # --- THIS IS THE NEW LINK TO YOUR AUTH MODEL ---
    # We link to the model specified in settings.py (which will be 'users.CustomUser')
    # We make it the primary_key for efficiency. This means a Student's ID
    # will be the same as their CustomUser's ID.
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='student_profile' # Lets you do user.student_profile
    )
    
    # --- All your existing profile fields ---
    full_name = models.CharField(max_length=100)
    email = models.EmailField(max_length=254, unique=True)
    phone = PhoneNumberField(region='IN', unique=True)
    gender = models.CharField(max_length=1, choices=[('M', 'MALE'), ('F', 'FEMALE')])
    dob = models.DateField()
    
    # --- REMOVED 'reg_no' ---
    # It is no longer needed here! The "source of truth" is now
    # this model's linked 'user.registration_no' field.
    # To access it from a student object: student.user.registration_no
    
    class SemesterChoices(models.IntegerChoices):
        SEMESTER_1 = 1, "Semester 1"
        SEMESTER_2 = 2, "Semester 2"
        SEMESTER_3 = 3, "Semester 3"
        SEMESTER_4 = 4, "Semester 4"
        SEMESTER_5 = 5, "Semester 5"
        SEMESTER_6 = 6, "Semester 6"
        SEMESTER_7 = 7, "Semester 7"
        SEMESTER_8 = 8, "Semester 8"
    semester = models.PositiveSmallIntegerField(choices=SemesterChoices.choices)

    class GroupChoices(models.IntegerChoices):
        GROUP_1 = 1, "GROUP 1"
        GROUP_2 = 2, "GROUP 2"
        GROUP_3 = 3, "GROUP 3"
        GROUP_4 = 4, "GROUP 4"
        GROUP_5 = 5, "GROUP 5"
        GROUP_6 = 6, "GROUP 6"
        GROUP_7 = 7, "GROUP 7"
        GROUP_8 = 8, "GROUP 8"
        GROUP_9 = 9, "GROUP 9"
        GROUP_10 = 10, "GROUP 10"
    group = models.PositiveIntegerField(choices=GroupChoices.choices)
    
    COURSECHOICE = [
        ('BTECH', 'BTECH'), ('MTECH', 'MTECH'), ('BCA', 'BCA'),
        ('MCA', 'MCA'), ('DIPLOMA', 'DIPLOMA'), ('BSC', 'BSC'),
        ('MSC', 'MSC'), ('BBA', 'BBA'), ('MBA', 'MBA'),
        ('PHARMA', 'PHARMA')
    ]
    course = models.CharField(max_length=10, choices=COURSECHOICE)
    
    def __str__(self):
        return self.full_name

class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance')
    # date = models.DateField(default=timezone.localdate)
    # status = models.CharField(max_length=2, choices=[('AB', 'ABSENT'),
    #                                                  ('PR', 'PRESENT'),
    #                                                  ('LV', 'LEAVE'),
    #                                                  ])
    class SemesterChoices(models.IntegerChoices):
        SEMESTER_1 = 1, "Semester 1"
        SEMESTER_2 = 2, "Semester 2"
        SEMESTER_3 = 3, "Semester 3"
        SEMESTER_4 = 4, "Semester 4"
        SEMESTER_5 = 5, "Semester 5"
        SEMESTER_6 = 6, "Semester 6"
        SEMESTER_7 = 7, "Semester 7"
        SEMESTER_8 = 8, "Semester 8"
    semester = models.PositiveSmallIntegerField(choices=SemesterChoices.choices, default=1)
    total_classes = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(48)])
    attended_classes = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(48)])\
    
    @property
    def attendance_percentage(self):
        if self.total_classes > 0:
            return (self.attended_classes / self.total_classes) * 100
        return 0.0

    def clean(self):
        # This clean method is perfect.
        if self.attended_classes is not None and self.total_classes is not None:
            if self.attended_classes > self.total_classes:
                raise ValidationError(
                    'Attended classes cannot be greater than total classes.'
                )

    def __str__(self):
        # Add semester to the string representation
        return f"{self.student.full_name} - Sem {self.semester} Attendance"


class Result(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='results')
    semester = models.PositiveSmallIntegerField(choices=Student.SemesterChoices.choices)
    
    subjects_appeared = models.PositiveSmallIntegerField(
        null=True, blank=True,
    )
    cgpa = models.DecimalField(
        max_digits=4, 
        decimal_places=2,
        null=True, blank=True,
        validators=[
            MaxValueValidator(10.00),
            MinValueValidator(0.00)
        ],
    )
    
    SUBJECTS_PER_SEMESTER = 8 

    @property
    def total_no_of_subjects(self):
        return self.semester * self.SUBJECTS_PER_SEMESTER

    @property
    def subjects_not_appeared(self):
        if self.subjects_appeared is None:
            return None 
        
        return self.total_no_of_subjects - self.subjects_appeared

    def __str__(self):
        return f"Result for {self.student.full_name} (Sem {self.semester})"
    
class Fees(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='fees')
    amount = models.DecimalField(max_digits=10, decimal_places=2,validators=[MinValueValidator(0.00)])
    #due_date = models.DateField(null=True, blank=True)
    class SemesterChoices(models.IntegerChoices):
        SEMESTER_1 = 1, "Semester 1"
        SEMESTER_2 = 2, "Semester 2"
        SEMESTER_3 = 3, "Semester 3"
        SEMESTER_4 = 4, "Semester 4"
        SEMESTER_5 = 5, "Semester 5"
        SEMESTER_6 = 6, "Semester 6"
        SEMESTER_7 = 7, "Semester 7"
        SEMESTER_8 = 8, "Semester 8"
    semester = models.PositiveSmallIntegerField(choices=SemesterChoices.choices, default=1)
    status = models.CharField(max_length=4, choices=[('PAID', 'PAID'), ('DUE', 'DUE')])
    payment_mode = models.CharField(max_length=4, choices=[('CASH', 'CASH'), ('CARD', 'CARD'), ('NET', 'NETBANKING'), ('UPI', 'UPI')])
    payment_date = models.DateField()

class Hostel(models.Model):
    BH = [
        ('OBH', 'OLD BOYS HOSTEL'),
        ('OBA', 'OLD BOYS APARTMENT'),
        ('NBH1', 'NEW BOYS HOSTEL 1'),
        ('NBH2', 'NEW BOYS HOSTEL 2'),
        ('NBA', 'NEW BOYS APARTMENT'),
        ('KV1', 'KENDRIYA VIHAR 1'),
        ('KV2', 'KENDRIYA VIHAR 2'),
    ]
    GH = [
        ('NLH1', 'NEW LADIES HOSTEL 1'),
        ('NLH2', 'NEW LADIES HOSTEL 2'),
    ]

    student = models.OneToOneField(Student, on_delete=models.CASCADE, primary_key=True, related_name='hostel')
    room_number = models.CharField(max_length=10, null=True)
    beds = models.PositiveSmallIntegerField(validators=[MaxValueValidator(6)], null=True)
    hostel = models.CharField(max_length=4, choices=BH+GH, null=True)

    def __str__(self):
        return f"{self.student.full_name} : Hostel {self.get_hostel_display()}"
    
    def clean(self):
        """
        This is a built-in Django method for model-level validation.
        It runs before saving to ensure data integrity.
        """
        # 1. Check if the student object is available
        if not self.student:
            return # Cannot validate yet

        # 2. Get the list of valid hostel codes for the student's gender
        valid_hostels = []
        if self.student.gender == 'M':
            valid_hostels = [code for code, name in self.BH]
        elif self.student.gender == 'F':
            valid_hostels = [code for code, name in self.GH]

        # 3. Raise an error if the selected hostel is not in the valid list
        if self.hostel not in valid_hostels:
            raise ValidationError(
                f"The selected hostel '{self.get_hostel_name_display()}' "
                f"is not a valid option for a {self.student.get_gender_display()} student."
            )
        
class Library(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='library')
    book_title = models.CharField(max_length=100, null=True)
    BOOK_TYPES=[
        ('ED', 'EDUCATIONAL'),
        ('NV', 'NOVEL'),
        ('MG', 'MANGA'),
        ('JN', 'JOURNAL'),
    ]
    book_type = models.CharField(max_length=2, choices=BOOK_TYPES, null=True)
    borrow_date = models.DateField(null=True)
    return_date = models.DateField(null=True)

class Holiday(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='holiday')
    leave_date = models.DateField()
    reason = models.CharField(max_length=10)

class Feedback(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='feedback')
    description = models.TextField(blank=True)
    publish_date = models.DateTimeField(default=timezone.now)
    # ISSUE=[
    #     ('ILL', 'ILLNESS'),
    #     ('VISIT',  'VISITING SOMEONE'),
    #     ('OUT', 'OUTING'),
    #     ('EVENT', 'EVENT'),
    #     ('SHOP', 'SHOPPING'),
    # ]
    # issue_type = models.CharField(max_length=10, choices=ISSUE)

class Curriculum(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='curriculum')

    SEM1 = [
        ("IME", "MECHANICAL"), 
        ("IEE", "ELECTRONICS"), 
        ("MATHS1", "MATHEMATICS 1"), 
        ("PPS", "PROGRAMMING"), 
        ("PPSLAB", "PROGRAMMING LAB"), 
        ("IEELAB", "ELECTRONICS LAB"), 
        ("CADG", "ENGINEERING DRAWINGS"), 
        ("LS2", "LIFE SKILLS 2"),
    ]
    SEM2 = [
        ("DBE", "DATABASE"), 
        ("DCCN", "COMPUTER NETWORKING"), 
        ("DMGT", "DISCRETE MATHS"), 
        ("GCHEM", "GREEN CHEMISTRY"), 
        ("PYTHON", "PYTHON LAB"), 
        ("DBELAB", "DATABASE LAB"), 
        ("DCCNLAB", "COMPUTER NETWORKING LAB"), 
        ("UHV", "UNIVERSAL HUMAN VALUES"),
    ]

    SUBJECTS = [
        ('ODD', SEM1),
        ('EVEN', SEM2),
    ]

    subject = models.CharField(max_length=10, choices=SUBJECTS)

    def __str__(self):
        return f"{self.student.full_name} - {self.get_subject_display()}"
