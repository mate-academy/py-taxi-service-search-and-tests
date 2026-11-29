from django.test import TestCase

from taxi.forms import (
    CarSearchForm,
    DriverCreationForm,
    DriverLicenseUpdateForm,
    DriverSearchForm,
    ManufacturerSearchForm,
)


class DriverCreationFormTests(TestCase):
    def test_form_with_valid_data_is_valid(self) -> None:
        form_data = {
            "username": "new.driver",
            "password1": "Strong-pass-123",
            "password2": "Strong-pass-123",
            "license_number": "ABC12345",
            "first_name": "New",
            "last_name": "Driver",
        }
        form = DriverCreationForm(data=form_data)

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["license_number"], "ABC12345")
        self.assertEqual(form.cleaned_data["first_name"], "New")

    def test_form_with_invalid_license_is_not_valid(self) -> None:
        form_data = {
            "username": "new.driver",
            "password1": "Strong-pass-123",
            "password2": "Strong-pass-123",
            "license_number": "abc12345",
        }
        form = DriverCreationForm(data=form_data)

        self.assertFalse(form.is_valid())
        self.assertIn("license_number", form.errors)


class LicenseNumberValidationTests(TestCase):
    def check_license(self, license_number: str) -> bool:
        form = DriverLicenseUpdateForm(
            data={"license_number": license_number}
        )
        return form.is_valid()

    def test_correct_license_is_valid(self) -> None:
        self.assertTrue(self.check_license("ABC12345"))

    def test_license_too_short_is_not_valid(self) -> None:
        self.assertFalse(self.check_license("ABC1234"))

    def test_license_too_long_is_not_valid(self) -> None:
        self.assertFalse(self.check_license("ABC123456"))

    def test_license_with_lowercase_letters_is_not_valid(self) -> None:
        self.assertFalse(self.check_license("abc12345"))

    def test_license_starting_with_digits_is_not_valid(self) -> None:
        self.assertFalse(self.check_license("1BC12345"))

    def test_license_with_letters_at_the_end_is_not_valid(self) -> None:
        self.assertFalse(self.check_license("ABC1234X"))


class SearchFormsTests(TestCase):
    def test_search_forms_are_valid_when_empty(self) -> None:
        self.assertTrue(DriverSearchForm(data={"username": ""}).is_valid())
        self.assertTrue(CarSearchForm(data={"model": ""}).is_valid())
        self.assertTrue(ManufacturerSearchForm(data={"name": ""}).is_valid())

    def test_search_forms_keep_search_text(self) -> None:
        form = CarSearchForm(data={"model": "Corolla"})

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["model"], "Corolla")
