from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer

MANUFACTURER_URL = reverse("taxi:manufacturer-list")
CAR_URL = reverse("taxi:car-list")
DRIVER_URL = reverse("taxi:driver-list")


class PublicViewsTests(TestCase):
    def test_login_required_for_list_views(self):
        for url in (MANUFACTURER_URL, CAR_URL, DRIVER_URL):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn("/accounts/login/", response.url)


class PrivateViewsAndSearchTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="test_driver",
            password="testpassword123",
            license_number="ABC12345",
        )
        self.other_driver = get_user_model().objects.create_user(
            username="alex_pro",
            password="testpassword123",
            license_number="DEF67890",
        )
        self.client.force_login(self.user)

        self.toyota = Manufacturer.objects.create(
            name="Toyota",
            country="Japan",
        )
        self.bmw = Manufacturer.objects.create(
            name="BMW",
            country="Germany",
        )

        self.camry = Car.objects.create(
            model="Camry",
            manufacturer=self.toyota,
        )
        self.x5 = Car.objects.create(
            model="X5",
            manufacturer=self.bmw,
        )

    def test_retrieve_manufacturers(self):
        response = self.client.get(MANUFACTURER_URL)
        manufacturers = Manufacturer.objects.all()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["manufacturer_list"]),
            list(manufacturers),
        )
        self.assertTemplateUsed(response, "taxi/manufacturer_list.html")

    def test_search_manufacturers_by_name(self):
        response = self.client.get(MANUFACTURER_URL, {"name": "toy"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["manufacturer_list"]),
            [self.toyota],
        )

    def test_retrieve_cars(self):
        response = self.client.get(CAR_URL)
        cars = Car.objects.all()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["car_list"]), list(cars))
        self.assertTemplateUsed(response, "taxi/car_list.html")

    def test_search_cars_by_model(self):
        response = self.client.get(CAR_URL, {"model": "x5"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["car_list"]), [self.x5])

    def test_retrieve_drivers(self):
        response = self.client.get(DRIVER_URL)
        drivers = get_user_model().objects.all()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["driver_list"]),
            list(drivers),
        )
        self.assertTemplateUsed(response, "taxi/driver_list.html")

    def test_search_drivers_by_username(self):
        response = self.client.get(DRIVER_URL, {"username": "alex"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["driver_list"]),
            [self.other_driver],
        )

    def test_toggle_assign_to_car(self):
        url = reverse("taxi:toggle-car-assign", args=[self.camry.id])

        # Призначаємо водія на авто
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(self.user, self.camry.drivers.all())

        # Відкріплюємо водія від авто
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertNotIn(self.user, self.camry.drivers.all())

