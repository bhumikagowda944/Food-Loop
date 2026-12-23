"""core: tests. Shared helpers every squad uses: units (FL-030), distance (FL-031)."""

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase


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
