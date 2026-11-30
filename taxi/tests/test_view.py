from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Manufacturer, Car


class DriverTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(
            username="test_admin", password="12345"
        )
        self.client.force_login(self.user)

    def test_login_required(self):
        res1 = self.client.get(reverse("taxi:driver-list"))
        self.assertEqual(res1.status_code, 200)

        self.client.logout()
        res2 = self.client.get(reverse("taxi:driver-list"))
        self.assertNotEqual(res2.status_code, 200)

    def test_search_form(self):
        drivers = [
            {"username": "test_driverAB", "first_name": "Name",
             "last_name": "Lastname", "license_number": "BCE12345"},
            {"username": "test_driverBA", "first_name": "Namey",
             "last_name": "Lastnamey", "license_number": "ACD12345"},
            {"username": "test_driverDC", "first_name": "Namez",
             "last_name": "Lastnamez", "license_number": "ABC56789"}
        ]
        user_model = get_user_model()
        user_model.objects.bulk_create(
            [user_model(**driver) for driver in drivers]
        )
        url = reverse("taxi:driver-list")

        response_1 = self.client.get(url, {"username": "test_driverA"})
        self.assertEqual(len(response_1.context["driver_list"]), 1)

        response_2 = self.client.get(url, {"username": "test_driverB"})
        self.assertEqual(len(response_2.context["driver_list"]), 1)

        response_3 = self.client.get(url, {"username": "test_driverD"})
        self.assertEqual(len(response_3.context["driver_list"]), 1)

        response_4 = self.client.get(url, {"username": "test_driver"})
        self.assertEqual(len(response_4.context["driver_list"]), 3)

        response_5 = self.client.get(url, {"username": "test_driverAB"})
        self.assertEqual(len(response_5.context["driver_list"]), 1)

        response_6 = self.client.get(url, {"username": "test_driverBA"})
        self.assertEqual(len(response_6.context["driver_list"]), 1)


class CarTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(
            username="test_admin", password="12345"
        )
        self.client.force_login(self.user)

    def test_login_required(self):
        res1 = self.client.get(reverse("taxi:car-list"))
        self.assertEqual(res1.status_code, 200)

        self.client.logout()
        res2 = self.client.get(reverse("taxi:car-list"))
        self.assertNotEqual(res2.status_code, 200)

    def test_search_form(self):
        self.test_manufacturer = Manufacturer.objects.create(
            name="test_name", country="test_country"
        )
        Car.objects.bulk_create([
            Car(model="A", manufacturer_id=self.test_manufacturer.id),
            Car(model="B", manufacturer_id=self.test_manufacturer.id),
            Car(model="AB", manufacturer_id=self.test_manufacturer.id),
            Car(model="BA", manufacturer_id=self.test_manufacturer.id)
        ])

        self.client.force_login(self.user)
        url = reverse("taxi:car-list")

        response = self.client.get(url, {"model": "A"})
        self.assertEqual(len(response.context["car_list"]), 3)

        response_2 = self.client.get(url, {"model": "B"})
        self.assertEqual(len(response_2.context["car_list"]), 3)

        response_3 = self.client.get(url, {"model": "AB"})
        self.assertEqual(len(response_3.context["car_list"]), 1)

        response_4 = self.client.get(url, {"model": "BA"})
        self.assertEqual(len(response_4.context["car_list"]), 1)


class ManufacturerTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(
            username="test_admin", password="12345"
        )
        self.client.force_login(self.user)

    def test_login_required(self):
        res1 = self.client.get(reverse("taxi:manufacturer-list"))
        self.assertEqual(res1.status_code, 200)

        self.client.logout()
        res2 = self.client.get(reverse("taxi:manufacturer-list"))
        self.assertNotEqual(res2.status_code, 200)

    def test_search_form(self):
        Manufacturer.objects.bulk_create([
            Manufacturer(name="A", country="Japan"),
            Manufacturer(name="B", country="China"),
            Manufacturer(name="AB", country="India"),
            Manufacturer(name="BA", country="Indonesia"),
        ])
        url = reverse("taxi:manufacturer-list")

        response_1 = self.client.get(url, {"name": "A"})
        self.assertEqual(len(response_1.context["manufacturer_list"]), 3)

        response_2 = self.client.get(url, {"name": "B"})
        self.assertEqual(len(response_2.context["manufacturer_list"]), 3)

        response_3 = self.client.get(url, {"name": "AB"})
        self.assertEqual(len(response_3.context["manufacturer_list"]), 1)

        response_4 = self.client.get(url, {"name": "BA"})
        self.assertEqual(len(response_4.context["manufacturer_list"]), 1)
