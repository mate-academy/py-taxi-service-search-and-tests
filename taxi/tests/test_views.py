from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Driver, Manufacturer


class PublicManufacturerTests(TestCase):
    def test_login_required(self):
        response = self.client.get(reverse("taxi:manufacturer-list"))
        self.assertEqual(response.status_code, 302)


class PublicDriverTests(TestCase):
    def test_login_required(self):
        response = self.client.get(reverse("taxi:driver-list"))
        self.assertEqual(response.status_code, 302)

    def test_detail_login_required(self):
        driver = Driver.objects.create_user(
            username="test_driver",
            password="test_password",
            license_number="TEST-001",
        )
        url = reverse("taxi:driver-detail", kwargs={"pk": driver.pk})

        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)


class PublicCarTests(TestCase):
    def test_login_required(self):
        response = self.client.get(reverse("taxi:car-list"))
        self.assertEqual(response.status_code, 302)

    def test_detail_login_required(self):
        manufacturer = Manufacturer.objects.create(
            name="Toyota",
            country="Japan",
        )
        car = Car.objects.create(
            model="Toyota Camry",
            manufacturer=manufacturer,
        )
        url = reverse("taxi:car-detail", kwargs={"pk": car.pk})

        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)


class CarSearchTests(TestCase):
    def setUp(self):
        driver = Driver.objects.create_user(
            username="test_driver",
            password="test_password",
            license_number="TEST-002",
        )
        self.client.force_login(driver)

        manufacturer = Manufacturer.objects.create(
            name="Toyota",
            country="Japan",
        )
        self.matching_car = Car.objects.create(
            model="Toyota Camry",
            manufacturer=manufacturer,
        )
        Car.objects.create(
            model="Honda Civic",
            manufacturer=manufacturer,
        )

    def test_search_car_by_part_of_model(self):
        response = self.client.get(
            reverse("taxi:car-list"),
            {"model": "cam"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["object_list"]),
            [self.matching_car],
        )


class DriverSearchTests(TestCase):
    def setUp(self):
        matching_driver = Driver.objects.create_user(
            username="alex_driver",
            password="test_password",
            license_number="Test-003",
        )
        Driver.objects.create_user(
            username="sam_driver",
            password="test_password",
            license_number="TEST-004",
        )
        self.matching_driver = matching_driver
        self.client.force_login(matching_driver)

    def test_search_driver_by_part_of_username(self):
        res = self.client.get(
            reverse("taxi:driver-list"),
            {"username": "alex"},
        )

        self.assertEqual(res.status_code, 200)
        self.assertEqual(
            list(res.context["object_list"]),
            [self.matching_driver],
        )


class ManufacturerSearchTests(TestCase):
    def setUp(self):
        self.matching_manufacturer = Manufacturer.objects.create(
            name="Toyota Motors", country="Japan"
        )

        Manufacturer.objects.create(
            name="Honda",
            country="Japan",
        )

        driver = Driver.objects.create_user(
            username="test_driver",
            password="test_password",
            license_number="TEST-005",
        )
        self.client.force_login(driver)

    def test_search_manufacturer_by_part_of_name(self):
        res = self.client.get(
            reverse("taxi:manufacturer-list"),
            {"name": "toy"},
        )

        self.assertEqual(res.status_code, 200)
        self.assertEqual(
            list(res.context["object_list"]),
            [self.matching_manufacturer],
        )
