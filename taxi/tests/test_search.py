from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer

MANUFACTURER_LIST_URL = reverse("taxi:manufacturer-list")
CAR_LIST_URL = reverse("taxi:car-list")
DRIVER_LIST_URL = reverse("taxi:driver-list")


class SearchTests(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username="admin.user",
            password="test12345",
            license_number="ADM12345",
        )
        self.client.force_login(self.user)

        self.toyota = Manufacturer.objects.create(
            name="Toyota",
            country="Japan",
        )
        self.bmw = Manufacturer.objects.create(name="BMW", country="Germany")
        Car.objects.create(model="Corolla", manufacturer=self.toyota)
        Car.objects.create(model="Camry", manufacturer=self.toyota)
        Car.objects.create(model="X5", manufacturer=self.bmw)
        get_user_model().objects.create_user(
            username="joyce.byers",
            password="test12345",
            license_number="JOY12345",
        )
        get_user_model().objects.create_user(
            username="jim.hopper",
            password="test12345",
            license_number="JIM12345",
        )

    def test_search_manufacturers_by_name(self) -> None:
        response = self.client.get(MANUFACTURER_LIST_URL, {"name": "toy"})

        self.assertEqual(
            list(response.context["manufacturer_list"]),
            [self.toyota],
        )

    def test_search_cars_by_model(self) -> None:
        response = self.client.get(CAR_LIST_URL, {"model": "co"})
        models = [car.model for car in response.context["car_list"]]

        self.assertEqual(models, ["Corolla"])

    def test_search_drivers_by_username(self) -> None:
        response = self.client.get(DRIVER_LIST_URL, {"username": "JIM"})
        usernames = [
            driver.username for driver in response.context["driver_list"]
        ]

        self.assertEqual(usernames, ["jim.hopper"])

    def test_empty_search_returns_all_objects(self) -> None:
        response = self.client.get(CAR_LIST_URL, {"model": ""})

        self.assertEqual(len(response.context["car_list"]), 3)

    def test_search_without_results_shows_message(self) -> None:
        response = self.client.get(DRIVER_LIST_URL, {"username": "nobody"})

        self.assertEqual(len(response.context["driver_list"]), 0)
        self.assertContains(response, "There are no drivers in the service.")

    def test_search_form_keeps_search_text(self) -> None:
        response = self.client.get(CAR_LIST_URL, {"model": "Camry"})
        search_form = response.context["search_form"]

        self.assertEqual(search_form.initial["model"], "Camry")
        self.assertContains(response, 'value="Camry"')

    def test_pagination_keeps_search_text(self) -> None:
        for number in range(6):
            Car.objects.create(
                model=f"Prius {number}",
                manufacturer=self.toyota,
            )
        response = self.client.get(CAR_LIST_URL, {"model": "Prius"})

        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["car_list"]), 5)
        self.assertContains(response, "?model=Prius&amp;page=2")

        response = self.client.get(
            CAR_LIST_URL,
            {"model": "Prius", "page": 2},
        )
        self.assertEqual(len(response.context["car_list"]), 1)
