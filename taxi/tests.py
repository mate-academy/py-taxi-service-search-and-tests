from os.path import exists

from django.test import TestCase, SimpleTestCase
from django.urls import reverse
from django.core.exceptions import ValidationError

from taxi.models import Manufacturer, Driver, Car
from taxi.forms import (
    validate_license_number,
    DriverLicenseUpdateForm,
    DriverCreationForm,
)


class ManufacturerSearchTest(TestCase):
    def setUp(self):
        Manufacturer.objects.create(name="Toyota", country="Japan")
        Manufacturer.objects.create(name="Honda", country="Japan")
        Manufacturer.objects.create(name="Volkswagen", country="Germany")

        user = Driver.objects.create_user(username="user123")
        self.client.force_login(user)

    def test_search_by_name(self):
        response = self.client.get(
            reverse("taxi:manufacturer-list"),
            {"name": "toy"}
        )

        self.assertEqual(response.status_code, 200)
        manufacturers_response = response.context["manufacturer_list"]
        self.assertEqual(len(manufacturers_response), 1)
        self.assertEqual(manufacturers_response[0].name, "Toyota")

    def test_search_case_insensitive(self):
        response = self.client.get(
            reverse("taxi:manufacturer-list"),
            {"name": "TOYOTA"}
        )

        self.assertEqual(response.status_code, 200)
        manufacturers_response = response.context["manufacturer_list"]
        self.assertEqual(len(manufacturers_response), 1)
        self.assertEqual(manufacturers_response[0].name, "Toyota")

    def test_search_without_results(self):
        response = self.client.get(
            reverse("taxi:manufacturer-list"),
            {"name": "Ferrari"}
        )

        self.assertEqual(response.status_code, 200)
        manufacturers_response = response.context["manufacturer_list"]
        self.assertEqual(len(manufacturers_response), 0)

    def test_search_empty(self):
        response = self.client.get(
            reverse("taxi:manufacturer-list"),
            {"name": ""}
        )

        self.assertEqual(response.status_code, 200)
        manufacturers_response = response.context["manufacturer_list"]

        manufacturers = [
            manufacturer.name for manufacturer in manufacturers_response
        ]
        expected_manufacturers = ["Honda", "Toyota", "Volkswagen"]
        self.assertCountEqual(
            manufacturers,
            expected_manufacturers
        )


class CarSearchTest(TestCase):
    def setUp(self):
        toyota = Manufacturer.objects.create(name="Toyota", country="Japan")
        honda = Manufacturer.objects.create(name="Honda", country="Japan")
        Car.objects.create(model="Yaris", manufacturer=toyota)
        Car.objects.create(model="Civic", manufacturer=honda)
        Car.objects.create(model="Corolla", manufacturer=toyota)
        Car.objects.create(model="Corolla Cross", manufacturer=toyota)

        user = Driver.objects.create_user(username="user123")
        self.client.force_login(user)

    def test_search_by_model(self):
        response = self.client.get(
            reverse("taxi:car-list"),
            {"model": "Corolla"}
        )

        self.assertEqual(response.status_code, 200)
        cars_response = response.context["car_list"]

        cars = [car.model for car in cars_response]
        expected_models = ["Corolla", "Corolla Cross"]
        self.assertCountEqual(cars, expected_models)

    def test_search_case_insensitive(self):
        response = self.client.get(
            reverse("taxi:car-list"),
            {"model": "yArIs"}
        )

        self.assertEqual(response.status_code, 200)
        cars_response = response.context["car_list"]
        self.assertEqual(len(cars_response), 1)
        self.assertEqual(cars_response[0].model, "Yaris")

    def test_search_without_results(self):
        response = self.client.get(
            reverse("taxi:car-list"),
            {"model": "Ferrari"}
        )

        self.assertEqual(response.status_code, 200)
        cars_response = response.context["car_list"]
        self.assertEqual(len(cars_response), 0)

    def test_search_empty(self):
        response = self.client.get(
            reverse("taxi:car-list"),
            {"model": ""}
        )

        self.assertEqual(response.status_code, 200)
        cars_response = response.context["car_list"]

        models = [car.model for car in cars_response]
        expected_models = ["Corolla", "Corolla Cross", "Civic", "Yaris"]
        self.assertCountEqual(models, expected_models)


class DriverSearchTest(TestCase):
    def setUp(self):
        user = Driver.objects.create_user(
            username="artur",
            license_number="111"
        )
        Driver.objects.create_user(username="artur123", license_number="222")
        Driver.objects.create_user(username="pedro", license_number="333")
        Driver.objects.create_user(username="mario", license_number="444")

        self.client.force_login(user)

    def test_search_by_username(self):
        response = self.client.get(
            reverse("taxi:driver-list"),
            {"username": "artur"}
        )

        self.assertEqual(response.status_code, 200)
        drivers_response = response.context["driver_list"]
        self.assertEqual(len(drivers_response), 2)

        drivers = [driver.username for driver in drivers_response]
        expected_drivers = ["artur", "artur123"]

        self.assertCountEqual(drivers, expected_drivers)

    def test_search_case_insensitive(self):
        response = self.client.get(
            reverse("taxi:driver-list"),
            {"username": "PEDRO"}
        )

        self.assertEqual(response.status_code, 200)
        drivers_response = response.context["driver_list"]
        self.assertEqual(len(drivers_response), 1)
        self.assertEqual(drivers_response[0].username, "pedro")

    def test_search_without_results(self):
        response = self.client.get(
            reverse("taxi:driver-list"),
            {"username": "Fernando"}
        )

        self.assertEqual(response.status_code, 200)
        drivers_response = response.context["driver_list"]
        self.assertEqual(len(drivers_response), 0)

    def test_search_empty(self):
        response = self.client.get(
            reverse("taxi:driver-list"),
            {"username": ""}
        )

        self.assertEqual(response.status_code, 200)
        drivers_response = response.context["driver_list"]
        drivers = [driver.username for driver in drivers_response]
        expected_drivers = ["artur", "artur123", "pedro", "mario"]
        self.assertCountEqual(drivers, expected_drivers)


class LicenseNumberValidationTest(SimpleTestCase):
    def test_valid_license_number(self):
        self.assertEqual(validate_license_number("ABC12345"), "ABC12345")

    def test_invalid_license_number(self):
        invalid_license_numbers = [
            "ABC1234",
            "abc12345",
            "A1C12345",
            "ABC12A45"
        ]

        for license_number in invalid_license_numbers:
            with self.subTest(license_number=license_number):
                with self.assertRaises(ValidationError):
                    validate_license_number(license_number)


class DriverLicenseUpdateFormTest(TestCase):
    def test_valid_license_number(self):
        form = DriverLicenseUpdateForm(data={"license_number": "ABC12345"})
        self.assertTrue(form.is_valid(), form.errors)

    def test_invalid_license_number(self):
        form = DriverLicenseUpdateForm(data={"license_number": "abc12345"})
        self.assertFalse(form.is_valid(), form.errors)
        self.assertIn("license_number", form.errors)

    def test_update_license_number(self):
        driver = Driver.objects.create_user(
            username="driver",
            license_number="ABC12345"
        )
        form = DriverLicenseUpdateForm(
            data={"license_number": "XYZ98765"},
            instance=driver
        )
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        driver.refresh_from_db()
        self.assertEqual(driver.license_number, "XYZ98765")


class DriverCreationFormTest(TestCase):
    def setUp(self):
        self.data = {
            "username": "artur",
            "first_name": "Artur",
            "last_name": "Silva",
            "license_number": "ABC12345",
            "password1": "StrongPassword@123",
            "password2": "StrongPassword@123",
        }

    def test_create_driver_with_valid_data(self):
        form = DriverCreationForm(self.data)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        driver = Driver.objects.get(username="artur")
        self.assertEqual(driver.username, "artur")
        self.assertEqual(driver.license_number, "ABC12345")
        self.assertTrue(driver.check_password(form.cleaned_data["password1"]))

    def test_create_driver_with_invalid_license_number(self):
        self.data["license_number"] = "abc12345"
        form = DriverCreationForm(self.data)
        self.assertFalse(form.is_valid(), form.errors)
        self.assertIn("license_number", form.errors)
        self.assertFalse(Driver.objects.filter(username="artur").exists())
