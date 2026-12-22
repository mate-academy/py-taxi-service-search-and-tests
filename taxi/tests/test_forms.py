from django.test import TestCase

from taxi.forms import (
    CarSearchForm,
    DriverCreationForm,
    DriverLicenseUpdateForm,
    DriverSearchForm,
    ManufacturerSearchForm,
)


class DriverFormTests(TestCase):
    def test_creation_form_with_valid_data(self):
        form_data = {
            "username": "new_driver",
            "password1": "Str0ngPass!42",
            "password2": "Str0ngPass!42",
            "first_name": "Test",
            "last_name": "Driver",
            "license_number": "ABC12345",
        }
        form = DriverCreationForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["license_number"], "ABC12345")

    def test_creation_form_validates_license_number(self):
        form = DriverCreationForm(data={"license_number": "abc12345"})
        self.assertIn("license_number", form.errors)

    def test_license_update_form_with_valid_number(self):
        form = DriverLicenseUpdateForm(data={"license_number": "XYZ98765"})
        self.assertTrue(form.is_valid())

    def test_license_update_form_with_invalid_numbers(self):
        cases = {
            "ABC1234": "License number should consist of 8 characters",
            "ABC123456": "License number should consist of 8 characters",
            "abc12345": "First 3 characters should be uppercase letters",
            "AB112345": "First 3 characters should be uppercase letters",
            "ABC1234X": "Last 5 characters should be digits",
        }
        for license_number, error in cases.items():
            with self.subTest(license_number=license_number):
                form = DriverLicenseUpdateForm(
                    data={"license_number": license_number}
                )
                self.assertFalse(form.is_valid())
                self.assertEqual(form.errors["license_number"], [error])


class SearchFormTests(TestCase):
    def test_search_field_is_optional(self):
        for form_class in (
            DriverSearchForm,
            CarSearchForm,
            ManufacturerSearchForm,
        ):
            with self.subTest(form=form_class.__name__):
                self.assertTrue(form_class(data={}).is_valid())
