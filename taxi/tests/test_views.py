from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer

MANUFACTURER_LIST_URL = reverse("taxi:manufacturer-list")
CAR_LIST_URL = reverse("taxi:car-list")
DRIVER_LIST_URL = reverse("taxi:driver-list")


class SearchTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="test_admin",
            password="password123",
            license_number="ADM12345",
        )
        self.client.force_login(self.user)

    def test_search_manufacturer_by_name(self):
        manufacturer1 = Manufacturer.objects.create(
            name="Toyota",
            country="Japan"
        )
        manufacturer2 = Manufacturer.objects.create(name="Ford", country="USA")

        response = self.client.get(MANUFACTURER_LIST_URL, {"name": "Toy"})

        self.assertIn(manufacturer1, response.context["manufacturer_list"])
        self.assertNotIn(
            manufacturer2,
            response.context["manufacturer_list"]
        )

    def test_search_car_by_model(self):
        manufacturer = Manufacturer.objects.create(
            name="Toyota",
            country="Japan"
        )

        car1 = Car.objects.create(model="Camry", manufacturer=manufacturer)
        car2 = Car.objects.create(model="Prius", manufacturer=manufacturer)

        response = self.client.get(CAR_LIST_URL, {"model": "Cam"})

        self.assertIn(car1, response.context["car_list"])
        self.assertNotIn(car2, response.context["car_list"])

    def test_search_driver_by_username(self):
        driver2 = get_user_model().objects.create_user(
            username="jack_driver",
            password="password123",
            license_number="JCK12345",
        )

        response = self.client.get(DRIVER_LIST_URL, {"username": "jack"})

        self.assertIn(driver2, response.context["driver_list"])
        self.assertNotIn(self.user, response.context["driver_list"])


class CoreViewsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="test_user",
            password="password123",
            license_number="TST12345",
        )

    def test_login_required(self):
        response = self.client.get(CAR_LIST_URL)
        self.assertEqual(response.status_code, 302)

    def test_car_list_authenticated(self):
        self.client.force_login(self.user)
        response = self.client.get(CAR_LIST_URL)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "taxi/car_list.html")
