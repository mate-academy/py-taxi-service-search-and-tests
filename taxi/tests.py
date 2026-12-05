from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.forms import DriverCreationForm, DriverLicenseUpdateForm
from taxi.models import Car, Manufacturer


class ModelsAndFormsTests(TestCase):
    def setUp(self) -> None:
        self.user_model = get_user_model()
        self.manufacturer = Manufacturer.objects.create(
            name="Toyota",
            country="Japan",
        )
        self.driver = self.user_model.objects.create_user(
            username="ivan_driver",
            password="StrongPassword123",
            license_number="ABC12345",
        )
        self.car = Car.objects.create(
            model="Camry",
            manufacturer=self.manufacturer,
        )
        self.car.drivers.add(self.driver)

    def test_manufacturer_str(self) -> None:
        self.assertEqual(str(self.manufacturer), "Toyota Japan")

    def test_car_str_and_drivers(self) -> None:
        self.assertEqual(str(self.car), "Camry")
        self.assertIn(self.driver, self.car.drivers.all())

    def test_driver_creation_form_valid_license(self) -> None:
        form = DriverCreationForm(
            data={
                "username": "petro_driver",
                "first_name": "Petro",
                "last_name": "Petrenko",
                "license_number": "DEF54321",
                "password1": "StrongPassword123",
                "password2": "StrongPassword123",
            }
        )
        self.assertTrue(form.is_valid())

    def test_driver_license_update_form_invalid_license(self) -> None:
        form = DriverLicenseUpdateForm(
            instance=self.driver,
            data={"license_number": "12345ABC"},
        )
        self.assertFalse(form.is_valid())

        self.assertIn("license_number", form.errors)


class ViewsAndSearchTests(TestCase):
    def setUp(self) -> None:
        self.user_model = get_user_model()
        self.user = self.user_model.objects.create_user(
            username="test_user",
            password="StrongPassword123",
            license_number="ABC12345",
        )
        self.other_driver = self.user_model.objects.create_user(
            username="olena_k",
            password="StrongPassword123",
            license_number="XYZ98765",
        )
        self.toyota = Manufacturer.objects.create(
            name="Toyota",
            country="Japan",
        )
        self.honda = Manufacturer.objects.create(
            name="Honda",
            country="Japan",
        )
        self.camry = Car.objects.create(
            model="Camry",
            manufacturer=self.toyota,
        )
        self.civic = Car.objects.create(
            model="Civic",
            manufacturer=self.honda,
        )

    def test_login_required_for_list_views(self) -> None:
        for url_name in [
            "taxi:manufacturer-list",
            "taxi:car-list",
            "taxi:driver-list",
        ]:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 302)

    def test_search_manufacturers_by_name(self) -> None:
        self.client.force_login(self.user)
        response = self.client.get(
            reverse("taxi:manufacturer-list"),
            {"query": "Toy"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.toyota, response.context["manufacturer_list"])
        self.assertNotIn(self.honda, response.context["manufacturer_list"])

    def test_search_cars_by_model(self) -> None:
        self.client.force_login(self.user)
        response = self.client.get(
            reverse("taxi:car-list"),
            {"query": "Cam"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.camry, response.context["car_list"])
        self.assertNotIn(self.civic, response.context["car_list"])

    def test_search_drivers_by_username(self) -> None:
        self.client.force_login(self.user)
        response = self.client.get(
            reverse("taxi:driver-list"),
            {"query": "olena"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.other_driver, response.context["driver_list"])
        self.assertNotIn(self.user, response.context["driver_list"])
