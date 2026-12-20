from django.test import TestCase
from django.urls import reverse

from accounts.models import User

PASSWORD = "Str0ng!Pass-77"
ROLES = {"DONOR": "donor", "NGO": "ngo", "COLLECTOR": "collector", "ADMIN": "admin"}


class DashboardTests(TestCase):
    def setUp(self):
        self.users = {}
        for role in ROLES:
            self.users[role] = User.objects.create_user(f"{role.lower()}@x.com", PASSWORD, role=role, is_verified=True)

    def test_each_role_opens_only_its_own_dashboard(self):
        for role, user in self.users.items():
            self.client.force_login(user)
            for other_role, page in ROLES.items():
                response = self.client.get(reverse(f"dashboards:{page}"))
                expected = 200 if role == other_role else 403
                self.assertEqual(response.status_code, expected, f"{role} opening {page}")

    def test_home_sends_each_role_to_its_page(self):
        for role, user in self.users.items():
            self.client.force_login(user)
            response = self.client.get(reverse("dashboards:home"))
            self.assertRedirects(response, reverse(f"dashboards:{ROLES[role]}"), fetch_redirect_response=False)

    def test_not_logged_in_goes_to_login_with_next(self):
        response = self.client.get(reverse("dashboards:ngo"))
        self.assertRedirects(response, "/accounts/login/?next=/dashboard/ngo/")

    def test_page_is_not_cached(self):
        self.client.force_login(self.users["DONOR"])
        self.assertIn("no-store", self.client.get(reverse("dashboards:donor"))["Cache-Control"])

    def test_admin_sees_pending_ngo(self):
        User.objects.create_user("new@ngo.com", PASSWORD, role="NGO", organization_name="Pending Org", is_verified=False)
        self.client.force_login(self.users["ADMIN"])
        self.assertContains(self.client.get(reverse("dashboards:admin")), "Pending Org")

    def test_unverified_ngo_sees_warning(self):
        user = User.objects.create_user("n@ngo.com", PASSWORD, role="NGO", is_verified=False)
        self.client.force_login(user)
        self.assertContains(self.client.get(reverse("dashboards:ngo")), "not verified yet")
