from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'role', 'vehicle_id', 'created_at']
    fieldsets = UserAdmin.fieldsets + (
        ('Edge Profile', {'fields': ('role', 'vehicle_id', 'device_type')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)