from django.core.cache import cache
from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import User

PASSWORD = "Str0ng!Pass-77"


class LoginTests(TestCase):
    def setUp(self):
        cache.clear()
        self.url = reverse("accounts:login")
        self.user = User.objects.create_user("Amy@x.com", PASSWORD, first_name="Amy", last_name="B")

    def test_page_has_csrf_and_fields(self):
        response = self.client.get(self.url)
        self.assertContains(response, "csrfmiddlewaretoken")
        self.assertContains(response, 'name="remember_me"')

    def test_login_works_with_any_email_case(self):
        response = self.client.post(self.url, {"username": "AMY@X.COM", "password": PASSWORD})
        self.assertRedirects(response, reverse("dashboards:home"), fetch_redirect_response=False)

    def test_same_error_for_wrong_password_unknown_email_and_inactive_user(self):
        wrong = self.client.post(self.url, {"username": "amy@x.com", "password": "bad"})
        unknown = self.client.post(self.url, {"username": "no@x.com", "password": "bad"})
        self.user.is_active = False
        self.user.save()
        inactive = self.client.post(self.url, {"username": "amy@x.com", "password": PASSWORD})
        for response in (wrong, unknown, inactive):
            self.assertContains(response, "Invalid email or password.")

    def test_locked_after_5_wrong_attempts(self):
        for i in range(5):
            self.client.post(self.url, {"username": "amy@x.com", "password": "bad"})
        response = self.client.post(self.url, {"username": "amy@x.com", "password": PASSWORD})
        self.assertContains(response, "Too many failed attempts")

    def test_next_url(self):
        response = self.client.post(self.url, {"username": "amy@x.com", "password": PASSWORD, "next": "https://evil.com/"})
        self.assertNotIn("evil.com", response["Location"])
        self.client.post(reverse("accounts:logout"))
        response = self.client.post(self.url, {"username": "amy@x.com", "password": PASSWORD, "next": "/accounts/password-change/"})
        self.assertEqual(response["Location"], "/accounts/password-change/")

    def test_remember_me_and_logout(self):
        self.client.post(self.url, {"username": "amy@x.com", "password": PASSWORD})
        self.assertTrue(self.client.session.get_expire_at_browser_close())
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)   # GET not allowed
        self.client.post(reverse("accounts:logout"))
        self.client.post(self.url, {"username": "amy@x.com", "password": PASSWORD, "remember_me": "on"})
        self.assertFalse(self.client.session.get_expire_at_browser_close())

    def test_csrf_is_checked(self):
        response = Client(enforce_csrf_checks=True).post(self.url, {"username": "a", "password": "b"})
        self.assertEqual(response.status_code, 403)
