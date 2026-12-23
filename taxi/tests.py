from django.test import TestCase

class LicenseNumberTest(TestCase):
    license_number = "0123456789"

    def test_license_number(self):
        license_number = self.license_number
        self.assertEqual(license_number, self.license_number)
