from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class ModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        cls.driver = get_user_model().objects.create_user(
            username="john",
            password="test12345",
            first_name="John",
            last_name="Smith",
            license_number="ABC12345",
        )

    def test_manufacturer_str(self):
        self.assertEqual(str(self.manufacturer), "Toyota Japan")

    def test_manufacturers_ordered_by_name(self):
        Manufacturer.objects.create(name="Audi", country="Germany")
        names = [item.name for item in Manufacturer.objects.all()]
        self.assertEqual(names, ["Audi", "Toyota"])

    def test_driver_str(self):
        self.assertEqual(str(self.driver), "john (John Smith)")

    def test_driver_get_absolute_url(self):
        self.assertEqual(
            self.driver.get_absolute_url(),
            reverse("taxi:driver-detail", args=[self.driver.pk]),
        )

    def test_car_str(self):
        car = Car.objects.create(model="Camry", manufacturer=self.manufacturer)
        self.assertEqual(str(car), "Camry")
