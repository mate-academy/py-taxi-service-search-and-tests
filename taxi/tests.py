from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Car, Manufacturer


class TaxiSearchAndViewsTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.driver = user_model.objects.create_user(
            username="ghost_driver",
            password="StrongPassword123",
            license_number="ABC12345",
        )
        self.other_driver = user_model.objects.create_user(
            username="alex_pro",
            password="StrongPassword123",
            license_number="XYZ98765",
        )
        self.manufacturer_a = Manufacturer.objects.create(
            name="Toyota",
            country="Japan",
        )
        self.manufacturer_b = Manufacturer.objects.create(
            name="BMW",
            country="Germany",
        )
        self.car_a = Car.objects.create(
            model="Camry",
            manufacturer=self.manufacturer_a,
        )
        self.car_b = Car.objects.create(
            model="M5",
            manufacturer=self.manufacturer_b,
        )
        self.client.force_login(self.driver)

    def test_login_required_for_lists(self):
        self.client.logout()
        for url_name in (
            "taxi:driver-list",
            "taxi:car-list",
            "taxi:manufacturer-list",
        ):
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 302)

    def test_search_drivers_by_username(self):
        url = reverse("taxi:driver-list")
        response = self.client.get(url, {"username": "ghost"})
        self.assertEqual(response.status_code, 200)
        drivers = list(response.context["driver_list"])
        self.assertEqual(drivers, [self.driver])

    def test_search_cars_by_model(self):
        url = reverse("taxi:car-list")
        response = self.client.get(url, {"model": "cam"})
        self.assertEqual(response.status_code, 200)
        cars = list(response.context["car_list"])
        self.assertEqual(cars, [self.car_a])

    def test_search_manufacturers_by_name(self):
        url = reverse("taxi:manufacturer-list")
        response = self.client.get(url, {"name": "bmw"})
        self.assertEqual(response.status_code, 200)
        manufacturers = list(response.context["manufacturer_list"])
        self.assertEqual(manufacturers, [self.manufacturer_b])
