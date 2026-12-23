"""accounts: models. Accounts squad: users, roles, organizations, login."""

from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Food Loop's user. Empty on purpose for now: it exists so that
    AUTH_USER_MODEL points at our own model before the first migrate.
    FL-006 (Sai Kumar) adds email login, phone, consent_at, status and
    is_email_verified in the next migration (0002)."""
