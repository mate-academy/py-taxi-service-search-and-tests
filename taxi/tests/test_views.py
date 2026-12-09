from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class BaseTaxiTestCase(TestCase):
    def setUp(self) -> None:
        self.driver = get_user_model().objects.create_user(
            username="ivan_driver",
            password="StrongPassword123!",
            first_name="Ivan",
            last_name="Petrenko",
            license_number="ABC12345",
        )
        self.manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        self.car = Car.objects.create(
            model="Camry", manufacturer=self.manufacturer
        )


class PublicAccessTest(BaseTaxiTestCase):
    def test_guest_redirected_to_login(self) -> None:
        for url in [
            reverse("taxi:index"),
            reverse("taxi:car-list"),
            reverse("taxi:driver-list"),
            reverse("taxi:manufacturer-list"),
            reverse("taxi:car-detail", kwargs={"pk": self.car.pk}),
            reverse("taxi:driver-detail", kwargs={"pk": self.driver.pk}),
        ]:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn(reverse("login"), response["Location"])


class PrivateViewsTest(BaseTaxiTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.client.force_login(self.driver)

    def test_main_pages_open(self) -> None:
        for url_name in [
            "taxi:index",
            "taxi:manufacturer-list",
            "taxi:car-list",
            "taxi:driver-list",
            "taxi:car-create",
            "taxi:driver-create",
            "taxi:manufacturer-create",
        ]:
            with self.subTest(url_name=url_name):
                response = self.client.get(reverse(url_name))
                self.assertEqual(response.status_code, 200)

    def test_index_counters_and_visits(self) -> None:
        response = self.client.get(reverse("taxi:index"))
        self.assertEqual(response.context["num_drivers"], 1)
        self.assertEqual(response.context["num_cars"], 1)
        self.assertEqual(response.context["num_manufacturers"], 1)
        self.assertEqual(response.context["num_visits"], 1)

        response = self.client.get(reverse("taxi:index"))
        self.assertEqual(response.context["num_visits"], 2)

    def test_detail_pages(self) -> None:
        response = self.client.get(
            reverse("taxi:car-detail", kwargs={"pk": self.car.pk})
        )
        self.assertContains(response, "Camry")
        response = self.client.get(
            reverse("taxi:driver-detail", kwargs={"pk": self.driver.pk})
        )
        self.assertContains(response, "ABC12345")

    def test_pagination_is_5_per_page(self) -> None:
        for i in range(7):
            Car.objects.create(
                model=f"Model{i}", manufacturer=self.manufacturer
            )
        response = self.client.get(reverse("taxi:car-list"))
        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["car_list"]), 5)
        response = self.client.get(reverse("taxi:car-list"), {"page": 2})
        self.assertEqual(len(response.context["car_list"]), 3)

    def test_create_manufacturer(self) -> None:
        response = self.client.post(
            reverse("taxi:manufacturer-create"),
            {"name": "Ford", "country": "USA"},
        )
        self.assertRedirects(response, reverse("taxi:manufacturer-list"))
        self.assertTrue(Manufacturer.objects.filter(name="Ford").exists())

    def test_create_car(self) -> None:
        response = self.client.post(
            reverse("taxi:car-create"),
            {
                "model": "Corolla",
                "manufacturer": self.manufacturer.pk,
                "drivers": [self.driver.pk],
            },
        )
        self.assertRedirects(response, reverse("taxi:car-list"))
        car = Car.objects.get(model="Corolla")
        self.assertIn(self.driver, car.drivers.all())

    def test_create_driver(self) -> None:
        response = self.client.post(
            reverse("taxi:driver-create"),
            {
                "username": "new_driver",
                "first_name": "Oleh",
                "last_name": "Koval",
                "license_number": "QWE11223",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            get_user_model().objects.filter(username="new_driver").exists()
        )

    def test_update_driver_license(self) -> None:
        response = self.client.post(
            reverse("taxi:driver-update", kwargs={"pk": self.driver.pk}),
            {"license_number": "XYZ98765"},
        )
        self.assertRedirects(response, reverse("taxi:driver-list"))
        self.driver.refresh_from_db()
        self.assertEqual(self.driver.license_number, "XYZ98765")

    def test_delete_driver_redirects_to_list(self) -> None:
        other = get_user_model().objects.create_user(
            username="other", password="x", license_number="DEF67890"
        )
        response = self.client.post(
            reverse("taxi:driver-delete", kwargs={"pk": other.pk})
        )
        self.assertRedirects(response, reverse("taxi:driver-list"))
        self.assertFalse(get_user_model().objects.filter(pk=other.pk).exists())

    def test_delete_car(self) -> None:
        response = self.client.post(
            reverse("taxi:car-delete", kwargs={"pk": self.car.pk})
        )
        self.assertRedirects(response, reverse("taxi:car-list"))
        self.assertFalse(Car.objects.filter(pk=self.car.pk).exists())

    def test_toggle_assign_to_car(self) -> None:
        url = reverse("taxi:toggle-car-assign", kwargs={"pk": self.car.pk})

        self.client.post(url)
        self.assertIn(self.driver, self.car.drivers.all())

        self.client.post(url)
        self.assertNotIn(self.driver, self.car.drivers.all())

    def test_toggle_assign_to_missing_car_returns_404(self) -> None:
        response = self.client.post(
            reverse("taxi:toggle-car-assign", kwargs={"pk": 9999})
        )
        self.assertEqual(response.status_code, 404)

    def test_search_drivers_by_username(self) -> None:
        other_driver = get_user_model().objects.create_user(
            username="petro_rider",
            password="StrongPassword123!",
            license_number="DEF67890",
        )
        response = self.client.get(
            reverse("taxi:driver-list"), {"username": "ivan"}
        )
        self.assertEqual(response.status_code, 200)
        drivers = list(response.context["driver_list"])
        self.assertIn(self.driver, drivers)
        self.assertNotIn(other_driver, drivers)

    def test_search_cars_by_model(self) -> None:
        other_manufacturer = Manufacturer.objects.create(
            name="Ford", country="USA"
        )
        other_car = Car.objects.create(
            model="Focus", manufacturer=other_manufacturer
        )
        response = self.client.get(
            reverse("taxi:car-list"), {"model": "Cam"}
        )
        self.assertEqual(response.status_code, 200)
        cars = list(response.context["car_list"])
        self.assertIn(self.car, cars)
        self.assertNotIn(other_car, cars)

    def test_search_manufacturers_by_name(self) -> None:
        other_manufacturer = Manufacturer.objects.create(
            name="Ford", country="USA"
        )
        response = self.client.get(
            reverse("taxi:manufacturer-list"), {"name": "Toy"}
        )
        self.assertEqual(response.status_code, 200)
        manufacturers = list(response.context["manufacturer_list"])
        self.assertIn(self.manufacturer, manufacturers)
        self.assertNotIn(other_manufacturer, manufacturers)
