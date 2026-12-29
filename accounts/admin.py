
"""accounts: admin. Accounts squad: users, roles, organizations, login."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm

from .models import User, Organization


class NewUserForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("email", "phone")


@admin.register(User)
class AccountUserAdmin(UserAdmin):
    add_form = NewUserForm
    list_display = ("email", "phone", "status", "is_email_verified", "is_staff")
    list_filter = ("status", "is_email_verified", "is_staff")
    search_fields = ("email", "phone")
    ordering = ("email",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Details",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "phone",
                    "consent_at",
                    "status",
                    "is_email_verified",
                    "organization",
                )
            },
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Dates", {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (None, {"fields": ("email", "phone", "password1", "password2")}),
    )


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "type",
        "area",
        "pincode",
        "status",
        "accepts_food",
    )

    list_filter = ("type", "status", "accepts_food")
    search_fields = ("name", "area", "pincode", "license_no")
    readonly_fields = ("created_at", "updated_at")
