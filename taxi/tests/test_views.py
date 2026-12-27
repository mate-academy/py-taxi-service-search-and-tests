from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Manufacturer, Car

MANUFACTURER_URL = reverse("taxi:manufacturer-list")
CAR_URL = reverse("taxi:car-list")
DRIVER_URL = reverse("taxi:driver-list")


class PublicManufacturerTest(TestCase):
    def test_login_required(self):
        res = self.client.get(MANUFACTURER_URL)
        self.assertNotEqual(res.status_code, 200)


class PrivateManufacturerTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="Test",
            password="Test123",
        )
        self.client.force_login(self.user)

    def test_retrieve_manufacturers(self):
        Manufacturer.objects.create(name="Test", country="Test")
        Manufacturer.objects.create(name="Test2", country="Test2")
        res = self.client.get(MANUFACTURER_URL)
        self.assertEqual(res.status_code, 200)
        manufacturers = Manufacturer.objects.all()
        self.assertEqual(
            list(res.context["manufacturer_list"]), list(manufacturers)
        )
        self.assertTemplateUsed(res, "taxi/manufacturer_list.html")

    def test_search_manufacturer(self):
        toyota = Manufacturer.objects.create(name="Toyota", country="Test")
        Manufacturer.objects.create(name="Test", country="Test2")
        res = self.client.get(MANUFACTURER_URL, {"name": "toy"})
        self.assertEqual(list(res.context["manufacturer_list"]), [toyota])


class PublicCarTest(TestCase):
    def test_login_required(self):
        res = self.client.get(CAR_URL)
        self.assertNotEqual(res.status_code, 200)


class PrivateCarTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="Test",
            password="Test123",
        )
        self.client.force_login(self.user)

    def test_retrieve_manufacturers(self):
        manufacturer = Manufacturer.objects.create(name="Test", country="Test")
        Car.objects.create(model="Test", manufacturer=manufacturer)
        Car.objects.create(model="Test1", manufacturer=manufacturer)
        res = self.client.get(CAR_URL)
        self.assertEqual(res.status_code, 200)
        cars = Car.objects.all()
        self.assertEqual(list(res.context["car_list"]), list(cars))
        self.assertTemplateUsed(res, "taxi/car_list.html")

    def test_search_manufacturer(self):
        manufacturer = Manufacturer.objects.create(
            name="Toyota",
            country="Test"
        )
        camry = Car.objects.create(model="Camry", manufacturer=manufacturer)
        Car.objects.create(model="Test1", manufacturer=manufacturer)
        res = self.client.get(CAR_URL, {"model": "cam"})
        self.assertEqual(list(res.context["car_list"]), [camry])


class PublicDriverTest(TestCase):
    def test_login_required(self):
        res = self.client.get(DRIVER_URL)
        self.assertNotEqual(res.status_code, 200)


class PrivateDriverTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="Test",
            password="Test123",
        )
        self.client.force_login(self.user)

    def test_retrieve_manufacturers(self):
        get_user_model().objects.create(
            username="Test2",
            password="Test123",
            first_name="Test",
            last_name="Test",
            license_number="ABC12345"
        )

        res = self.client.get(DRIVER_URL)
        self.assertEqual(res.status_code, 200)
        drivers = get_user_model().objects.all()
        self.assertEqual(list(res.context["driver_list"]), list(drivers))
        self.assertTemplateUsed(res, "taxi/driver_list.html")

    def test_search_manufacturer(self):
        john = get_user_model().objects.create_user(
            username="john",
            password="Test123",
            license_number="ABC12345",
        )
        res = self.client.get(DRIVER_URL, {"username": "joh"})
        self.assertEqual(list(res.context["driver_list"]), [john])
