from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from taxi.forms import CarForm
from taxi.models import Manufacturer, Car


class CarFormTest(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_superuser(
            username="test_admin", password="12345"
        )
        self.test_driver = get_user_model().objects.create(
            username="test_driver", password="12345",
            first_name="test_first", last_name="test_last",
            license_number="ABC12345"
        )
        self.test_manufacturer = Manufacturer.objects.create(
            name="test_name", country="test_country"
        )

    def test_form_is_valid(self):
        test_data = {"model": "TestModel",
                     "manufacturer": self.test_manufacturer.id,
                     "drivers": [self.test_driver.id]
                     }
        form = CarForm(data=test_data)
        self.assertTrue(form.is_valid())

    def test_search_form(self):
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


class ManufacturerFormTest(TestCase):

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_superuser(
            username="test_admin",
            password="12345"
        )
        self.client.force_login(self.user)

    def test_form_is_valid(self):
        form_data = {
            "name": "Test_manufacturer_name",
            "country": "test_manufacturer_country"
        }
        url = reverse("taxi:manufacturer-create")
        response = self.client.post(url, form_data)
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(
            reverse("taxi:manufacturer-list")),
            form_data["name"]
        )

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


class DriverFormTest(TestCase):

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_superuser(
            username="test_admin",
            password="12345"
        )
        self.client.force_login(self.user)

    def test_form_is_valid(self):
        form_data = {
            "username": "test_driver", "password1": "Test_password123",
            "password2": "Test_password123", "first_name": "Name",
            "last_name": "Lastname", "license_number": "BCE12345"
        }
        url = reverse("taxi:driver-create")
        response = self.client.post(url, form_data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(get_user_model().objects.all().count(), 2)
        self.assertContains(self.client.get(
            reverse("taxi:driver-list")),
            form_data["username"]
        )

    def test_search_form(self):
        drivers = [
            {"username": "test_driverAB", "first_name": "Name",
             "last_name": "Lastname", "license_number": "BCE12345"},
            {"username": "test_driverBA", "first_name": "Namey",
             "last_name": "Lastnamey", "license_number": "ABC12345"},
            {"username": "test_driverDC", "first_name": "Namez",
             "last_name": "Lastnamez", "license_number": "ABC56789"}
        ]
        user = get_user_model()
        user.objects.bulk_create([user(**driver) for driver in drivers])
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
