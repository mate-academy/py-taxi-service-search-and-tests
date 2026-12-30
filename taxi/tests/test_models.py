from django.contrib.auth import get_user_model
from django.test import TestCase

from taxi.models import Car, Manufacturer


class ModelTests(TestCase):
    def setUp(self):
        self.manufacturer = Manufacturer.objects.create(
            name="Toyota",
            country="Japan",
        )

    def test_manufacturer_str(self):
        self.assertEqual(str(self.manufacturer), "Toyota Japan")

    def test_driver_str(self):
        driver = get_user_model().objects.create_user(
            username="test_driver",
            password="Test12345!",
            first_name="John",
            last_name="Smith",
            license_number="ABC12345",
        )
        self.assertEqual(str(driver), "test_driver (John Smith)")

    def test_car_str(self):
        car = Car.objects.create(
            model="Corolla",
            manufacturer=self.manufacturer,
        )
        self.assertEqual(str(car), "Corolla")
