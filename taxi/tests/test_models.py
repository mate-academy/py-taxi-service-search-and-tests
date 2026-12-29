from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class ModelTests(TestCase):
    def test_manufacturer_str(self):
        manufacturer = Manufacturer(name="Toyota", country="Japan")

        self.assertEqual(str(manufacturer), "Toyota Japan")

    def test_driver_str(self):
        driver = get_user_model()(
            username="jdoe", first_name="John", last_name="Doe"
        )

        self.assertEqual(str(driver), "jdoe (John Doe)")

    def test_driver_str_without_names(self):
        driver = get_user_model()(username="jdoe")

        self.assertEqual(str(driver), "jdoe ( )")

    def test_car_str(self):
        self.assertEqual(str(Car(model="Camry")), "Camry")

    def test_driver_absolute_url(self):
        driver = get_user_model().objects.create_user(
            username="jdoe", license_number="ABC12345"
        )

        self.assertEqual(
            driver.get_absolute_url(),
            reverse("taxi:driver-detail", args=[driver.pk]),
        )

    def test_manufacturers_are_ordered_by_name(self):
        for name in ("Toyota", "Audi", "Ford"):
            Manufacturer.objects.create(name=name, country="Country")

        self.assertEqual(
            [item.name for item in Manufacturer.objects.all()],
            ["Audi", "Ford", "Toyota"],
        )
