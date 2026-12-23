from django.contrib import admin
from .models import Organization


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

    list_filter = (
        "type",
        "status",
        "accepts_food",
    )

    search_fields = (
        "name",
        "area",
        "pincode",
        "license_no",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )