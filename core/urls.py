
from django.contrib import admin
from django.urls import path

### added
from django.urls import include
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from . import views
from .forms import *

app_name = 'core'

urlpatterns = [
    path('', views.CustomLoginView.as_view(), name='login'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('logout/', views.custom_logout_view, name='logout'),
    path('homepage/', views.homepage, name='homepage'),
    path('profile/', views.profile_view, name='profile'),
    path('hostel/', views.hostel_view, name='hostel'),
    path('library/', views.library_view, name='library'),
    path('holiday/', views.holiday_view, name='holiday'),
    path('feedback/', views.feedback_view, name='feedback'),
    path('curriculum/', views.curriculum_view, name='curriculum'),
    path('result/', views.result_view, name='result'),
    path('fees/', views.fees_view, name='fees'),
    path('attendance/', views.attendance_view, name='attendance'),
    
]
