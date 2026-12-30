"""accounts: admin. Accounts squad: users, roles, organizations, login."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm

from .models import User, UserRole


class NewUserForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("email", "phone")


class UserRoleInline(admin.TabularInline):
    model = UserRole
    extra = 0


@admin.register(User)
class AccountUserAdmin(UserAdmin):
    add_form = NewUserForm
    inlines = (UserRoleInline,)
    list_display = ("email", "phone", "status", "is_email_verified", "is_staff")
    list_filter = ("status", "is_email_verified", "is_staff")
    search_fields = ("email", "phone")
    ordering = ("email",)
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Details", {"fields": ("first_name", "last_name", "phone", "consent_at", "status", "is_email_verified")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = ((None, {"fields": ("email", "phone", "password1", "password2")}),)

    def get_inlines(self, request, obj):
        # Roles are added after the user exists, so the Add user page has no Roles box.
        return self.inlines if obj else []
