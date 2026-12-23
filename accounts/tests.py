from django.test import TestCase

# Create your tests here.

from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Organization, OrgType


class OrganizationPincodeTests(TestCase):

    def create_organization(self, pincode):
        return Organization(
            name="Test Organization",
            type=OrgType.NGO,
            license_no="",
            address="Test Address",
            area="Bengaluru",
            pincode=pincode,
        )

    def test_valid_six_digit_pincode(self):
        organization = self.create_organization("560001")
        organization.full_clean()
        self.assertEqual(organization.pincode, "560001")

    def test_pincode_with_less_than_six_digits_is_invalid(self):
        organization = self.create_organization("56001")

        with self.assertRaises(ValidationError):
            organization.full_clean()

    def test_pincode_with_more_than_six_digits_is_invalid(self):
        organization = self.create_organization("5600011")

        with self.assertRaises(ValidationError):
            organization.full_clean()

    def test_pincode_with_letters_is_invalid(self):
        organization = self.create_organization("56AB01")

        with self.assertRaises(ValidationError):
            organization.full_clean()
