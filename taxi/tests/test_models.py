from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class ModelsTest(TestCase):
    def test_manufacturer_str(self) -> None:
        manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        self.assertEqual(str(manufacturer), "Toyota Japan")

    def test_manufacturer_ordering_by_name(self) -> None:
        Manufacturer.objects.create(name="Toyota", country="Japan")
        Manufacturer.objects.create(name="Audi", country="Germany")
        names = list(Manufacturer.objects.values_list("name", flat=True))
        self.assertEqual(names, ["Audi", "Toyota"])

    def test_driver_str(self) -> None:
        driver = get_user_model().objects.create_user(
            username="ivan",
            password="StrongPassword123!",
            first_name="Ivan",
            last_name="Petrenko",
            license_number="ABC12345",
        )
        self.assertEqual(str(driver), "ivan (Ivan Petrenko)")

    def test_driver_get_absolute_url(self) -> None:
        driver = get_user_model().objects.create_user(
            username="ivan",
            password="StrongPassword123!",
            license_number="ABC12345",
        )
        self.assertEqual(
            driver.get_absolute_url(),
            reverse("taxi:driver-detail", kwargs={"pk": driver.pk}),
        )

    def test_driver_license_number_is_unique(self) -> None:
        from django.db import IntegrityError, transaction

        user_model = get_user_model()
        user_model.objects.create_user(
            username="one", password="x", license_number="ABC12345"
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            user_model.objects.create_user(
                username="two", password="x", license_number="ABC12345"
            )

    def test_car_str(self) -> None:
        manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        car = Car.objects.create(model="Camry", manufacturer=manufacturer)
        self.assertEqual(str(car), "Camry")
        self.assertIsNotNone(car.pk)
