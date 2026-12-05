from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class ModelsTests(TestCase):
    def test_manufacturer_str(self):
        manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        self.assertEqual(str(manufacturer), "Toyota Japan")

    def test_driver_str(self):
        driver = get_user_model().objects.create_user(
            username="test.driver",
            password="test12345",
            first_name="Test",
            last_name="Driver",
            license_number="ABC12345",
        )
        self.assertEqual(str(driver), "test.driver (Test Driver)")

    def test_driver_license_number_is_saved(self):
        driver = get_user_model().objects.create_user(
            username="test.driver",
            password="test12345",
            license_number="ABC12345",
        )
        self.assertEqual(driver.license_number, "ABC12345")
        self.assertTrue(driver.check_password("test12345"))

    def test_driver_get_absolute_url(self):
        driver = get_user_model().objects.create_user(
            username="test.driver",
            password="test12345",
            license_number="ABC12345",
        )
        self.assertEqual(
            driver.get_absolute_url(),
            reverse("taxi:driver-detail", kwargs={"pk": driver.pk}),
        )

    def test_car_str(self):
        manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        car = Car.objects.create(model="Camry", manufacturer=manufacturer)
        self.assertEqual(str(car), "Camry")
