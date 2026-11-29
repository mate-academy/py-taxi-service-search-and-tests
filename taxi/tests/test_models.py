from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class ModelsTests(TestCase):
    def setUp(self) -> None:
        self.manufacturer = Manufacturer.objects.create(
            name="Toyota",
            country="Japan",
        )
        self.driver = get_user_model().objects.create_user(
            username="john.smith",
            password="test12345",
            first_name="John",
            last_name="Smith",
            license_number="JON12345",
        )

    def test_manufacturer_str(self) -> None:
        self.assertEqual(str(self.manufacturer), "Toyota Japan")

    def test_driver_str(self) -> None:
        self.assertEqual(str(self.driver), "john.smith (John Smith)")

    def test_driver_license_number_is_saved(self) -> None:
        self.assertEqual(self.driver.license_number, "JON12345")
        self.assertTrue(self.driver.check_password("test12345"))

    def test_driver_get_absolute_url(self) -> None:
        self.assertEqual(
            self.driver.get_absolute_url(),
            reverse("taxi:driver-detail", kwargs={"pk": self.driver.pk}),
        )

    def test_car_str(self) -> None:
        car = Car.objects.create(
            model="Corolla",
            manufacturer=self.manufacturer,
        )
        self.assertEqual(str(car), "Corolla")

    def test_manufacturers_are_ordered_by_name(self) -> None:
        Manufacturer.objects.create(name="Audi", country="Germany")
        Manufacturer.objects.create(name="BMW", country="Germany")
        names = list(Manufacturer.objects.values_list("name", flat=True))
        self.assertEqual(names, ["Audi", "BMW", "Toyota"])
