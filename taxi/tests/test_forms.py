from django.core.exceptions import ValidationError

from taxi.forms import (
    CarSearchForm,
    ManufacturerSearchForm,
    DriverSearchForm,
    validate_license_number,
)
from taxi.tests.base import BaseTest


class SearchFormTest(BaseTest):
    def test_valid_car_query(self):
        form = CarSearchForm(data={"model": "test"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["model"], "test")

    def test_valid_manufacturer_query(self):
        form = ManufacturerSearchForm(data={"name": "test"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["name"], "test")

    def test_valid_driver_query(self):
        form = DriverSearchForm(data={"username": "test"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["username"], "test")


class LicenseNumberValidationTest(BaseTest):
    def test_valid_license_number(self):
        self.assertTrue(validate_license_number("ABC12345"))

    def test_invalid_license_number(self):
        invalid_license_number_list = [
            "ABc12345",
            "ABC123452",
            "ABC1234",
            "",
            "ABC1234D",
            "AB123456",
        ]
        for number in invalid_license_number_list:
            with self.subTest(number=number):
                with self.assertRaises(ValidationError):
                    validate_license_number(number),
