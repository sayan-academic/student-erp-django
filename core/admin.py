
# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    
    list_display = ('registration_no', 'username', 'email', 'is_staff', 'is_active',)
    list_filter = ('is_staff', 'is_active', 'is_superuser',)
    
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('registration_no',)}),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('registration_no', 'first_name', 'last_name', 'email')}),
    )
    
    search_fields = ('registration_no', 'username', 'email')
    ordering = ('registration_no',)

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Student)
admin.site.register(Attendance)
admin.site.register(Result)
admin.site.register(Fees)
admin.site.register(Hostel)
admin.site.register(Library)
admin.site.register(Holiday)
admin.site.register(Feedback)
admin.site.register(Curriculum)
