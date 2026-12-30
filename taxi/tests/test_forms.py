from django.test import TestCase

from taxi.forms import DriverCreationForm, DriverLicenseUpdateForm


class DriverFormTests(TestCase):
    def test_creation_form_with_license_number_is_valid(self):
        form_data = {
            "username": "new_driver",
            "password1": "Test12345!",
            "password2": "Test12345!",
            "license_number": "ABC12345",
            "first_name": "John",
            "last_name": "Smith",
        }
        form = DriverCreationForm(data=form_data)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data, form_data)

    def test_invalid_license_numbers(self):
        invalid_numbers = (
            "ABC1234",
            "ABC123456",
            "abc12345",
            "AB112345",
            "ABC1234D",
        )
        for license_number in invalid_numbers:
            for form_class in (DriverCreationForm, DriverLicenseUpdateForm):
                with self.subTest(
                    license_number=license_number,
                    form=form_class.__name__,
                ):
                    form = form_class(data={"license_number": license_number})
                    self.assertIn("license_number", form.errors)
