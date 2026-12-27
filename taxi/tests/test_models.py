from django.contrib.auth import get_user_model
from django.test import TestCase

from taxi.models import Manufacturer, Car


class ModelsTests(TestCase):
    def test_manufacturer_str(self):
        manufacturer = Manufacturer.objects.create(name="Test", country="Test")
        self.assertEqual(
            str(manufacturer),
            f"{manufacturer.name} {manufacturer.country}",
        )

    def test_driver_str(self):
        driver = get_user_model().objects.create(
            username="Test",
            password="Test123",
            first_name="Test",
            last_name="Test",
        )
        self.assertEqual(str(driver),
                         f"{driver.username}"
                         f" ({driver.first_name}"
                         f" {driver.last_name})")

    def test_car_str(self):
        manufacturer = Manufacturer.objects.create(name="Test", country="Test")
        drivers = get_user_model().objects.create(
            username="Test",
            password="Test123",
            first_name="Test",
            last_name="Test",
            license_number="ABC12345"
        )
        car = Car.objects.create(manufacturer=manufacturer,
                                 model="Test")
        car.drivers.add(drivers)
        self.assertEqual(str(car), car.model)

    def test_driver_with_license_number(self):
        driver = get_user_model().objects.create_user(
            username="Test",
            password="Test123",
            first_name="Test",
            last_name="Test",
            license_number="ABC12345"
        )
        self.assertEqual(driver.username, "Test")
        self.assertEqual(driver.license_number, "ABC12345")
        self.assertTrue(driver.check_password("Test123"))
