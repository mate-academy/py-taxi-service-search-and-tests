from django.core.exceptions import ValidationError
from django.urls import reverse


from taxi.forms import (
    CarSearchForm,
    ManufacturerSearchForm,
    DriverSearchForm,
    validate_license_number,
)
from taxi.tests.base import BaseTest


CAR_LIST_URL = reverse("taxi:car-list")
MANUFACTURER_LIST_URL = reverse("taxi:manufacturer-list")
DRIVER_LIST_URL = reverse("taxi:driver-list")


class SearchFormTest(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.driver_list[0])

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

    def test_search_car(self):
        for i, car in enumerate(self.car_list):
            with self.subTest(i=i):
                response = self.client.get(CAR_LIST_URL, {"model": car.model})
                self.assertEqual(response.status_code, 200)
                self.assertQuerySetEqual(
                    response.context["car_list"],
                    [self.car_list[i]],
                    ordered=False,
                )

    def test_search_manufacturer(self):
        for i, man in enumerate(self.manufacturer_list):
            with self.subTest(i=i):
                response = self.client.get(
                    MANUFACTURER_LIST_URL,
                    {"name": man.name}
                )
                self.assertEqual(response.status_code, 200)
                self.assertQuerySetEqual(
                    response.context["manufacturer_list"],
                    [self.manufacturer_list[i]],
                    ordered=False,
                )

    def test_search_driver(self):
        for i, driver in enumerate(self.driver_list):
            with self.subTest(i=i):
                response = self.client.get(
                    DRIVER_LIST_URL, {"username": driver.username}
                )
                self.assertEqual(response.status_code, 200)
                self.assertQuerySetEqual(
                    response.context["driver_list"],
                    [self.driver_list[i]],
                    ordered=False,
                )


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
