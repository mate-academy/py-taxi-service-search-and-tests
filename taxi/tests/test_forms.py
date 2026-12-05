from django.test import TestCase

from taxi.forms import (
    CarSearchForm,
    DriverCreationForm,
    DriverLicenseUpdateForm,
    DriverSearchForm,
    ManufacturerSearchForm,
)


class DriverCreationFormTests(TestCase):
    def setUp(self):
        self.form_data = {
            "username": "new.driver",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
            "first_name": "New",
            "last_name": "Driver",
            "license_number": "ABC12345",
        }

    def test_form_with_valid_data(self):
        form = DriverCreationForm(data=self.form_data)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["license_number"], "ABC12345")

    def test_form_with_invalid_license_number(self):
        self.form_data["license_number"] = "abc12345"
        form = DriverCreationForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("license_number", form.errors)


class DriverLicenseUpdateFormTests(TestCase):
    def check_license(self, license_number):
        form = DriverLicenseUpdateForm(
            data={"license_number": license_number}
        )
        return form.is_valid()

    def test_valid_license_number(self):
        self.assertTrue(self.check_license("ABC12345"))

    def test_license_number_too_long(self):
        self.assertFalse(self.check_license("ABC123456"))

    def test_license_number_too_short(self):
        self.assertFalse(self.check_license("ABC1234"))

    def test_first_three_characters_not_uppercase(self):
        self.assertFalse(self.check_license("abc12345"))

    def test_first_three_characters_not_letters(self):
        self.assertFalse(self.check_license("AB123456"))

    def test_last_five_characters_not_digits(self):
        self.assertFalse(self.check_license("ABCD2345"))


class SearchFormsTests(TestCase):
    def test_search_forms_are_valid_when_empty(self):
        self.assertTrue(DriverSearchForm(data={}).is_valid())
        self.assertTrue(CarSearchForm(data={}).is_valid())
        self.assertTrue(ManufacturerSearchForm(data={}).is_valid())

    def test_search_forms_keep_query(self):
        form = CarSearchForm(data={"model": "Camry"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["model"], "Camry")
