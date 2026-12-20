from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class EmailBackend(ModelBackend):
    """Log in with email + password. Email is not case sensitive."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        User = get_user_model()
        email = username or kwargs.get("email")
        if not email or not password:
            return None

        try:
            user = User.objects.get(email__iexact=email.strip())
        except (User.DoesNotExist, User.MultipleObjectsReturned):
            # hash the password anyway so wrong emails take the same time as wrong passwords
            User().set_password(password)
            return None

        # user_can_authenticate() returns False for inactive users
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
