from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

User = get_user_model()


class EmailBackend(ModelBackend):
    def authenticate(self, request, email=None,
                     password=None, **kwargs):

        if not email or not password:
            return None

        try:
            user = User.objects.get(
                email__iexact=email.strip()
            )
        except (User.DoesNotExist,
                User.MultipleObjectsReturned):
            User().set_password(password)
            return None

        if (
            user.check_password(password)
             and self.user_can_authenticate(user)
             and user.status == "active"
             ):
            return user

        return None