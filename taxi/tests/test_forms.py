from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase

from taxi.forms import (
    CarForm,
    DriverCreationForm,
    DriverLicenseUpdateForm,
    validate_license_number,
)
from taxi.models import Manufacturer


class ValidateLicenseNumberTests(SimpleTestCase):
    def test_valid_number_is_returned(self):
        self.assertEqual(validate_license_number("ABC12345"), "ABC12345")

    def test_invalid_numbers(self):
        length = "License number should consist of 8 characters"
        letters = "First 3 characters should be uppercase letters"
        digits = "Last 5 characters should be digits"
        cases = (
            ("ABC1234", length),
            ("ABC123456", length),
            ("abc12345", letters),
            ("AbC12345", letters),
            ("AB112345", letters),
            ("ABC1234D", digits),
        )
        for license_number, message in cases:
            with self.subTest(license_number=license_number):
                with self.assertRaisesMessage(ValidationError, message):
                    validate_license_number(license_number)

    def test_empty_number(self):
        with self.assertRaisesMessage(
            ValidationError, "License number should consist of 8 characters"
        ):
            validate_license_number("")

    def test_non_ascii_characters_are_rejected(self):
        letters = "First 3 characters should be uppercase letters"
        digits = "Last 5 characters should be digits"
        cases = (
            ("\u00c4BC12345", letters),
            ("ABC" + "\u00b2" * 5, digits),
            ("ABC\u0661\u0662\u0663\u0664\u0665", digits),
        )
        for license_number, message in cases:
            with self.subTest(license_number=license_number):
                with self.assertRaisesMessage(ValidationError, message):
                    validate_license_number(license_number)


class DriverFormTests(TestCase):
    def creation_form(self, license_number):
        return DriverCreationForm(
            data={
                "username": "new_driver",
                "password1": "Str0ng-pass-phrase",
                "password2": "Str0ng-pass-phrase",
                "license_number": license_number,
                "first_name": "New",
                "last_name": "Driver",
            }
        )

    def test_creation_form_accepts_valid_license(self):
        form = self.creation_form("ABC12345")

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["license_number"], "ABC12345")
        self.assertEqual(form.cleaned_data["first_name"], "New")
        self.assertEqual(form.cleaned_data["last_name"], "Driver")

    def test_creation_form_rejects_invalid_license(self):
        form = self.creation_form("abc12345")

        self.assertFalse(form.is_valid())
        self.assertEqual(list(form.errors), ["license_number"])

    def test_update_form_accepts_valid_license(self):
        form = DriverLicenseUpdateForm(data={"license_number": "ABC12345"})

        self.assertTrue(form.is_valid())

    def test_update_form_rejects_invalid_license(self):
        form = DriverLicenseUpdateForm(data={"license_number": "ABC1234"})

        self.assertFalse(form.is_valid())
        self.assertEqual(list(form.errors), ["license_number"])

    def test_forms_require_license_number(self):
        forms = {
            "creation empty": self.creation_form(""),
            "update empty": DriverLicenseUpdateForm(
                data={"license_number": ""}
            ),
            "update missing": DriverLicenseUpdateForm(data={}),
        }
        for case, form in forms.items():
            with self.subTest(case=case):
                self.assertFalse(form.is_valid())
                self.assertEqual(
                    form.errors["license_number"], ["This field is required."]
                )


class CarFormTests(TestCase):
    def test_drivers_are_optional(self):
        manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        form = CarForm(
            data={"model": "Camry", "manufacturer": manufacturer.pk}
        )

        self.assertTrue(form.is_valid(), form.errors)
        self.assertQuerySetEqual(form.save().drivers.all(), [])
