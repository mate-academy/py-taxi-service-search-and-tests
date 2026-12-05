from django.test import TestCase

from taxi.forms import DriverCreationForm, DriverLicenseUpdateForm


class DriverFormTests(TestCase):
    def test_license_update_accepts_valid_number(self):
        form = DriverLicenseUpdateForm(data={"license_number": "ABC12345"})
        self.assertTrue(form.is_valid(), form.errors)

    def test_license_update_rejects_invalid_parts(self):
        for number in ("ABC1234", "abc12345", "ABC12X45"):
            with self.subTest(number=number):
                form = DriverLicenseUpdateForm(data={"license_number": number})
                self.assertFalse(form.is_valid())
                self.assertIn("license_number", form.errors)

    def test_driver_creation_validates_license_number(self):
        form = DriverCreationForm(data={"license_number": "abc12345"})
        self.assertFalse(form.is_valid())
        self.assertIn("license_number", form.errors)

    def test_driver_creation_hashes_password(self):
        password = "firewood-otter-739!"
        form = DriverCreationForm(data={
            "username": "alice",
            "license_number": "ALI12345",
            "password1": password,
            "password2": password,
        })
        self.assertTrue(form.is_valid(), form.errors)
        self.assertTrue(form.save().check_password(password))
