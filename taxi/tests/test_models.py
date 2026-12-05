from django.contrib.auth import get_user_model
from django.test import TestCase

from ..models import Car, Manufacturer


class ModelTests(TestCase):
    def test_manufacturer_str(self):
        manufacturer = Manufacturer.objects.create(
            name="test_manufacturer", country="test_country"
        )
        self.assertEqual(str(manufacturer), "test_manufacturer test_country")

    def test_driver_str_and_license(self):
        driver = get_user_model().objects.create_user(
            username="test",
            password="test_password",
            first_name="test_first",
            last_name="test_last",
            license_number="test_license",
        )
        self.assertEqual(
            str(driver),
            f"{driver.username} ({driver.first_name} {driver.last_name})",
        )
        self.assertEqual(driver.license_number, "test_license")

    def test_car_str(self):
        manufacturer = Manufacturer.objects.create(
            name="test_manufacturer",
            country="test_country",
        )

        car = Car.objects.create(
            model="test",
            manufacturer=manufacturer,
        )

        self.assertEqual(str(car), "test")
