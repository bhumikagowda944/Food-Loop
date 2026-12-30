"""accounts: tests. Accounts squad: users, roles, organizations, login."""

from django.contrib.auth.hashers import make_password
from django.db import IntegrityError, connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase

from accounts.models import User, UserRole


class UserModelTests(TestCase):
    def setUp(self):
        User.objects.create_user("sai@example.com", "Test@12345", phone="9876543210")

    def test_email_must_be_unique(self):
        with self.assertRaises(IntegrityError):
            User.objects.create_user("SAI@example.com", "Test@12345")

    def test_phone_must_be_unique(self):
        with self.assertRaises(IntegrityError):
            User.objects.create_user("other@example.com", "Test@12345", phone="9876543210")

    def test_many_users_can_have_no_phone(self):
        User.objects.create_user("a@example.com", "Test@12345")
        User.objects.create_user("b@example.com", "Test@12345", phone="")
        self.assertEqual(User.objects.filter(phone=None).count(), 2)

    def test_new_user_is_pending_and_not_verified(self):
        user = User.objects.get(email="sai@example.com")
        self.assertEqual(user.status, "pending")
        self.assertFalse(user.is_email_verified)

    def test_admin_can_add_user(self):
        admin = User.objects.create_superuser("admin@example.com", "Test@12345")
        self.client.force_login(admin)
        response = self.client.post(
            "/admin/accounts/user/add/",
            {
                "email": "new@example.com",
                "phone": "",
                "password1": "Str0ng@Pass99",
                "password2": "Str0ng@Pass99",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.get(email="new@example.com").has_usable_password())

    def test_login_ignores_capital_letters(self):
        self.assertTrue(self.client.login(username="Sai@Example.com", password="Test@12345"))

    def test_create_user_needs_email(self):
        with self.assertRaises(ValueError):
            User.objects.create_user("")

    def test_superuser_defaults(self):
        user = User.objects.create_superuser("boss@example.com", "Test@12345")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.status, "active")

    def test_superuser_flags_cannot_be_false(self):
        for flag in ("is_staff", "is_superuser"):
            with self.assertRaises(ValueError):
                User.objects.create_superuser("x@example.com", "Test@12345", **{flag: False})


class UserRoleTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("role@example.com", "Test@12345")

    def test_one_user_can_have_many_roles(self):
        UserRole.objects.create(user=self.user, role="receiver")
        UserRole.objects.create(user=self.user, role="volunteer")
        self.assertEqual(self.user.roles.count(), 2)

    def test_same_role_cannot_be_added_twice(self):
        UserRole.objects.create(user=self.user, role="receiver")
        with self.assertRaises(IntegrityError):
            UserRole.objects.create(user=self.user, role="receiver")

    def test_two_users_can_have_the_same_role(self):
        other = User.objects.create_user("other@example.com", "Test@12345")
        UserRole.objects.create(user=self.user, role="receiver")
        UserRole.objects.create(user=other, role="receiver")
        self.assertEqual(UserRole.objects.filter(role="receiver").count(), 2)

    def test_has_role(self):
        UserRole.objects.create(user=self.user, role="receiver")
        self.assertTrue(self.user.has_role("receiver"))
        self.assertFalse(self.user.has_role("volunteer"))

    def test_superuser_gets_no_role_by_itself(self):
        boss = User.objects.create_superuser("boss@example.com", "Test@12345")
        self.assertFalse(boss.has_role("admin"))

    def test_deleting_a_user_deletes_the_roles(self):
        UserRole.objects.create(user=self.user, role="receiver")
        self.user.delete()
        self.assertEqual(UserRole.objects.count(), 0)

    def test_admin_user_page_has_the_roles_box(self):
        self.client.force_login(User.objects.create_superuser("boss@example.com", "Test@12345"))
        response = self.client.get(f"/admin/accounts/user/{self.user.pk}/change/")
        self.assertContains(response, "roles-TOTAL_FORMS")


class OldUserMigrationTests(TransactionTestCase):
    """Makes old username users at 0001, then applies 0002. Uses the test database only."""

    def migrate(self, targets):
        MigrationExecutor(connection).migrate(targets)

    def test_old_users_survive_0002(self):
        latest = MigrationExecutor(connection).loader.graph.leaf_nodes()
        self.addCleanup(self.migrate, latest)
        before = [("accounts", "0001_initial")]
        self.migrate(before)
        Old = MigrationExecutor(connection).loader.project_state(before).apps.get_model("accounts", "User")
        password = make_password("Test@12345")
        for username, email in [
            ("first", ""),
            ("second", ""),
            ("rajath", "Rajath@Example.com"),
            ("copy", "rajath@example.com"),
        ]:
            Old.objects.create(username=username, email=email, password=password)
            Old.objects.filter(username="rajath").update(is_superuser=True)

        self.migrate([("accounts", "0002_custom_user")])
        self.migrate(latest)

        emails = list(User.objects.order_by("id").values_list("email", flat=True))
        self.assertEqual(
            emails[:3],
            [
                "first@foodloop.local",
                "second@foodloop.local",
                "rajath@example.com",
            ],
        )
        self.assertEqual(len(set(emails)), 4)
        self.assertTrue(self.client.login(username="First@FoodLoop.local", password="Test@12345"))
        self.assertEqual(User.objects.get(email="rajath@example.com").status, "active")
        self.assertEqual(User.objects.get(email="first@foodloop.local").status, "pending")
