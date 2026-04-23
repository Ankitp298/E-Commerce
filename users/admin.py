from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("email", "role", "is_active", "is_verified", "is_staff", "created_at")
    list_filter = ("role", "is_active", "is_verified", "is_staff")
    search_fields = ("email",)
    ordering = ("-created_at",)
    readonly_fields = ("id", "created_at", "updated_at", "last_login")

    fieldsets = (
        (None,              {"fields": ("id", "email", "password")}),
        ("Role & Status",   {"fields": ("role", "is_active", "is_verified")}),
        ("Permissions",     {"fields": ("is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Timestamps",      {"fields": ("created_at", "updated_at", "last_login")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "password1", "password2", "role", "is_active", "is_verified"),
        }),
    )