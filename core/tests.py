"""core: tests. Shared helpers every squad uses: units (FL-030), distance (FL-031)."""

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.template.loader import render_to_string
from django.test import TestCase

from core.forms import BootstrapFormMixin


class SetupTest(TestCase):
    def test_the_home_page_runs_on_postgresql(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Database: PostgreSQL")

    def test_our_own_user_model_is_in_place(self):
        self.assertEqual(settings.AUTH_USER_MODEL, "accounts.User")
        self.assertEqual(get_user_model()._meta.label, "accounts.User")

    def test_the_admin_login_page_opens(self):
        self.assertEqual(self.client.get("/admin/login/").status_code, 200)



class SampleForm(BootstrapFormMixin, forms.Form):
    email = forms.EmailField(
        label="Email address",
        help_text="Enter your email address.",
        required=True
    )


class FormIncludeTests(TestCase):

    def test_form_include_displays_label_help_and_error(self):
        form = SampleForm(data={"email": ""})
        form.is_valid()

        html = render_to_string(
            "includes/form.html",
            {"form": form}
        )

        self.assertIn("Email address", html)
        self.assertIn("Enter your email address.", html)
        self.assertIn("This field is required.", html)

    def test_invalid_field_gets_bootstrap_classes(self):
        form = SampleForm(data={"email": ""})
        form.is_valid()

        classes = form.fields["email"].widget.attrs["class"]

        self.assertIn("form-control", classes)
        self.assertIn("is-invalid", classes)

