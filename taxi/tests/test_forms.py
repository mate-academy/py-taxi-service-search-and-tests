from django.test import TestCase

from taxi.forms import DriverCreationForm, DriverLicenseUpdateForm


class FormsTests(TestCase):
    def test_driver_creation_form_is_valid(self):
        form_data = {
            "username": "new_driver",
            "first_name": "Ivan",
            "last_name": "Petrenko",
            "license_number": "ABC12345",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        }
        form = DriverCreationForm(data=form_data)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["license_number"], "ABC12345")

    def test_driver_license_update_form_valid(self):
        form = DriverLicenseUpdateForm(data={"license_number": "XYZ98765"})
        self.assertTrue(form.is_valid())

    def test_driver_license_invalid_length(self):
        form = DriverLicenseUpdateForm(data={"license_number": "ABC123"})
        self.assertFalse(form.is_valid())
        self.assertIn("license_number", form.errors)

    def test_driver_license_invalid_first_three_letters(self):
        form = DriverLicenseUpdateForm(data={"license_number": "abC12345"})
        self.assertFalse(form.is_valid())
        self.assertIn("license_number", form.errors)

    def test_driver_license_invalid_last_five_digits(self):
        form = DriverLicenseUpdateForm(data={"license_number": "ABC1234A"})
        self.assertFalse(form.is_valid())
        self.assertIn("license_number", form.errors)
        