from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer

DRIVER_LIST_URL = reverse("taxi:driver-list")
CAR_LIST_URL = reverse("taxi:car-list")
MANUFACTURER_LIST_URL = reverse("taxi:manufacturer-list")


class SearchTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="admin",
            password="test-password",
            license_number="ADM00000",
        )

    def setUp(self):
        self.client.force_login(self.user)

    def search(self, url, context_name, attribute, **params):
        response = self.client.get(url, params)
        self.assertEqual(response.status_code, 200)
        return [
            getattr(instance, attribute)
            for instance in response.context[context_name]
        ]


class DriverSearchTests(SearchTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        for number, username in enumerate(("john_smith", "Johnny", "kate")):
            get_user_model().objects.create_user(
                username=username,
                password="test-password",
                license_number=f"DRV0000{number}",
            )

    def find(self, **params):
        return self.search(
            DRIVER_LIST_URL, "driver_list", "username", **params
        )

    def test_partial_case_insensitive_match(self):
        self.assertCountEqual(
            self.find(username="JOHN"), ["john_smith", "Johnny"]
        )

    def test_empty_search_shows_all_drivers(self):
        self.assertCountEqual(
            self.find(username=""),
            ["admin", "john_smith", "Johnny", "kate"],
        )

    def test_no_match(self):
        response = self.client.get(DRIVER_LIST_URL, {"username": "nobody"})

        self.assertQuerySetEqual(response.context["driver_list"], [])
        self.assertContains(response, "No drivers found.")

    def test_search_text_stays_in_form(self):
        response = self.client.get(DRIVER_LIST_URL, {"username": "kat"})

        self.assertEqual(
            response.context["search_form"]["username"].value(), "kat"
        )
        self.assertContains(response, 'value="kat"')


class CarSearchTests(SearchTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        for model in ("Camry", "Camry Hybrid", "Corolla"):
            Car.objects.create(model=model, manufacturer=manufacturer)

    def find(self, **params):
        return self.search(CAR_LIST_URL, "car_list", "model", **params)

    def test_partial_case_insensitive_match(self):
        self.assertCountEqual(
            self.find(model="CAMRY"), ["Camry", "Camry Hybrid"]
        )

    def test_empty_search_shows_all_cars(self):
        self.assertCountEqual(
            self.find(model=""), ["Camry", "Camry Hybrid", "Corolla"]
        )

    def test_no_match(self):
        response = self.client.get(CAR_LIST_URL, {"model": "Civic"})

        self.assertQuerySetEqual(response.context["car_list"], [])
        self.assertContains(response, "No cars found.")

    def test_search_text_stays_in_form(self):
        response = self.client.get(CAR_LIST_URL, {"model": "Coro"})

        self.assertEqual(
            response.context["search_form"]["model"].value(), "Coro"
        )
        self.assertContains(response, 'value="Coro"')


class ManufacturerSearchTests(SearchTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        for name in ("Ford", "Land Rover", "Rover", "Toyota"):
            Manufacturer.objects.create(name=name, country="Country")

    def find(self, **params):
        return self.search(
            MANUFACTURER_LIST_URL, "manufacturer_list", "name", **params
        )

    def test_partial_case_insensitive_match(self):
        self.assertEqual(self.find(name="ROVER"), ["Land Rover", "Rover"])

    def test_empty_search_shows_all_manufacturers(self):
        self.assertEqual(
            self.find(name=""), ["Ford", "Land Rover", "Rover", "Toyota"]
        )

    def test_no_match(self):
        response = self.client.get(MANUFACTURER_LIST_URL, {"name": "Honda"})

        self.assertQuerySetEqual(response.context["manufacturer_list"], [])
        self.assertContains(response, "No manufacturers found.")

    def test_search_text_stays_in_form(self):
        response = self.client.get(MANUFACTURER_LIST_URL, {"name": "Toy"})

        search_form = response.context["search_form"]
        self.assertEqual(search_form["name"].value(), "Toy")
        self.assertContains(response, 'value="Toy"')


class SearchPaginationTests(SearchTestCase):
    def test_search_is_kept_between_pages(self):
        for number in range(6):
            Manufacturer.objects.create(
                name=f"Match {number}", country="Country"
            )
        Manufacturer.objects.create(name="Other", country="Country")

        first_page = self.client.get(MANUFACTURER_LIST_URL, {"name": "match"})
        second_page = self.client.get(
            MANUFACTURER_LIST_URL, {"name": "match", "page": 2}
        )

        self.assertContains(first_page, "?name=match&amp;page=2")
        self.assertContains(second_page, "?name=match&amp;page=1")
        self.assertQuerySetEqual(
            second_page.context["manufacturer_list"],
            Manufacturer.objects.filter(name="Match 5"),
        )
