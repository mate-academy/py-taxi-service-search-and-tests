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
