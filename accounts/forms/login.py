from django import forms
from django.contrib.auth import authenticate

GENERIC_ERROR = "Invalid email or password."


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    remember_me = forms.BooleanField(required=False)

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        email = cleaned.get("email")
        password = cleaned.get("password")

        if email and password:
            self.user = authenticate(
                self.request,
                email=email,
                password=password
            )

            if self.user is None:
                raise forms.ValidationError(GENERIC_ERROR)

        return cleaned

    def get_user(self):
        return self.user