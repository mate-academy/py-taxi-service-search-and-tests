from django.contrib.auth import get_user_model
from django.test import TestCase

from taxi.forms import (
    CarSearchForm,
    DriverCreationForm,
    DriverLicenseUpdateForm,
    DriverSearchForm,
    ManufacturerSearchForm,
    validate_license_number,
)


class LicenseValidationTest(TestCase):
    def test_valid_license(self) -> None:
        self.assertEqual(validate_license_number("ABC12345"), "ABC12345")

    def test_invalid_licenses(self) -> None:
        for value in [
            "ABC1234",
            "ABC123456",
            "abc12345",
            "AB112345",
            "ABCD2345",
        ]:
            with self.subTest(value=value):
                form = DriverLicenseUpdateForm(data={"license_number": value})
                self.assertFalse(form.is_valid())
                self.assertIn("license_number", form.errors)


class DriverFormsTest(TestCase):
    def setUp(self) -> None:
        self.driver = get_user_model().objects.create_user(
            username="ivan_driver",
            password="StrongPassword123!",
            license_number="ABC12345",
        )

    def test_license_update_form_valid(self) -> None:
        form = DriverLicenseUpdateForm(
            data={"license_number": "XYZ98765"}, instance=self.driver
        )
        self.assertTrue(form.is_valid())

    def test_creation_form_valid(self) -> None:
        form = DriverCreationForm(
            data={
                "username": "new_driver",
                "first_name": "Oleh",
                "last_name": "Koval",
                "license_number": "QWE11223",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            }
        )
        self.assertTrue(form.is_valid(), form.errors)

    def test_creation_form_invalid_license(self) -> None:
        form = DriverCreationForm(
            data={
                "username": "new_driver",
                "license_number": "bad",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("license_number", form.errors)


class SearchFormsTest(TestCase):
    def test_search_fields_are_optional(self) -> None:
        for form_class in (
            DriverSearchForm,
            CarSearchForm,
            ManufacturerSearchForm,
        ):
            with self.subTest(form=form_class.__name__):
                self.assertTrue(form_class(data={}).is_valid())

    def test_search_form_fields(self) -> None:
        self.assertIn("username", DriverSearchForm().fields)
        self.assertIn("model", CarSearchForm().fields)
        self.assertIn("name", ManufacturerSearchForm().fields)
