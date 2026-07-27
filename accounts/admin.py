from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User
# Register your models here.
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Role info", {"fields": ("role", "phone")}),
    )
    list_display = ("username", "email", "role", "is_staff")

admin.site.register(User, UserAdmin)