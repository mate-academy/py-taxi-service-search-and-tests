from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Manufacturer, Car


class ManufacturerSearchTest(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="driver1",
            password="testpassword123",
            license_number="ABC9999"
        )
        self.client.force_login(self.user)
        self.byd = Manufacturer.objects.create(
            name="BYD",
            country="China"
        )
        self.bmw = Manufacturer.objects.create(
            name="BMW",
            country="Germany"
        )
        self.url = reverse("taxi:manufacturer-list")

    def test_search_manufacturer_by_name(self):
        response = self.client.get(self.url, {"name": "BYD"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.byd, response.context["manufacturer_list"])
        self.assertNotIn(self.bmw, response.context["manufacturer_list"])


class DriverSearchTest(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="driver2",
            password="testpassword456",
            license_number="ABC00000",
        )
        self.client.force_login(self.user)

        self.john = user_model.objects.create_user(
            username="john",
            password="testpassword456",
            license_number="ABC00001",
        )
        self.peter = user_model.objects.create_user(
            username="peter",
            password="testpassword456",
            license_number="ABC00002",
        )
        self.url = reverse("taxi:driver-list")

    def test_search_driver_by_name(self):
        response = self.client.get(self.url, {"username": "john"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.john, response.context["driver_list"])
        self.assertNotIn(self.peter, response.context["driver_list"])


class CarSearchTest(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="driver2",
            password="testpassword456",
            license_number="ABC00001",
        )
        self.client.force_login(self.user)

        self.honda = Manufacturer.objects.create(name="Honda")
        self.renault = Manufacturer.objects.create(name="Renault")

        self.civic = Car.objects.create(
            model="civic",
            manufacturer=self.honda,
        )
        self.clio = Car.objects.create(
            model="clio",
            manufacturer=self.renault,
        )
        self.url = reverse("taxi:car-list")

    def test_search_car_by_model(self):
        response = self.client.get(self.url, {"model": "civic"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.civic, response.context["car_list"])
        self.assertNotIn(self.clio, response.context["car_list"])
