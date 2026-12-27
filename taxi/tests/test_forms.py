from django.test import TestCase

from taxi.forms import DriverLicenseUpdateForm


class DriverLicenseUpdateFormTest(TestCase):
    def test_valid_license_number(self):
        form = DriverLicenseUpdateForm(data={"license_number": "ABC12345"})

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["license_number"], "ABC12345")

    def test_invalid_license_numbers(self):
        invalid_numbers = {
            "too short": "ABC1234",
            "too long": "ABC123456",
            "lowercase letters": "abc12345",
            "digit among letters": "AB112345",
            "letter among digits": "ABC1234D",
        }

        for case, number in invalid_numbers.items():
            with self.subTest(case=case):
                form = DriverLicenseUpdateForm(
                    data={"license_number": number}
                )

                self.assertFalse(form.is_valid())
                self.assertIn("license_number", form.errors)
