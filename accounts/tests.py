from django.db import IntegrityError
from django.test import TestCase

from accounts.models import User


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
        response = self.client.post("/admin/accounts/user/add/", {
            "email": "new@example.com", "phone": "",
            "password1": "Str0ng@Pass99", "password2": "Str0ng@Pass99",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.get(email="new@example.com").has_usable_password())
