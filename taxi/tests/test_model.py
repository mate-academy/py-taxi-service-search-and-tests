from django.test import TestCase

from taxi.models import Manufacturer, Driver, Car


class TestStringMethods(TestCase):
    def test_manufacturer_str(self):
        manufacturer_obj = Manufacturer.objects.create(
            name="Test Name",
            country="Test Country"
        )
        self.assertEqual(str(manufacturer_obj), "Test Name Test Country")

    def test_driver_str(self):
        driver_obj = Driver.objects.create(
            username="test_driver",
            first_name="test_first_name",
            last_name="test_last_name",
            license_number="ABC12345"
        )
        self.assertEqual(
            str(driver_obj),
            f"{driver_obj.username} "
            f"({driver_obj.first_name} "
            f"{driver_obj.last_name})"
        )

    def test_car_str(self):
        manufacturer_obj = Manufacturer.objects.create(
            name="Test Name", country="Test Country"
        )
        car_obj = Car.objects.create(
            model="Test Car Model", manufacturer=manufacturer_obj
        )
        self.assertEqual(str(car_obj), car_obj.model)
