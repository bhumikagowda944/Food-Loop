"""accounts: admin. Accounts squad: users, roles, organizations, login."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User

# Django's own user admin for now; FL-010 makes it ours (search by email and phone, filters).
admin.site.register(User, UserAdmin)
