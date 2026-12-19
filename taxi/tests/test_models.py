from django.contrib.auth import get_user_model
from django.test import TestCase

from taxi.models import Car, Manufacturer


class ModelTests(TestCase):
    def test_manufacturer_str(self):
        manufacturer = Manufacturer.objects.create(
            name="Dacia",
            country="Romania"
        )
        self.assertEqual(
            str(manufacturer),
            f"{manufacturer.name} {manufacturer.country}"
        )

    def test_driver_str(self):
        driver = get_user_model().objects.create(
            username="john doe",
            password="passw0rd!23",
            first_name="John",
            last_name="Doe",
            license_number="AAA13579"
        )
        self.assertEqual(
            str(driver),
            f"{driver.username} ({driver.first_name} {driver.last_name})"
        )

    def test_car_str(self):
        manufacturer = Manufacturer.objects.create(
            name="Tatra",
            country="Czechia"
        )
        car = Car.objects.create(
            model="Phoenix",
            manufacturer=manufacturer
        )
        self.assertEqual(str(car), car.model)
