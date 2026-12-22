from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class SearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="john.smith",
            password="test12345",
            license_number="AAA00001",
        )
        get_user_model().objects.create_user(
            username="johnny",
            password="test12345",
            license_number="AAA00002",
        )
        get_user_model().objects.create_user(
            username="alice",
            password="test12345",
            license_number="AAA00003",
        )
        toyota = Manufacturer.objects.create(name="Toyota", country="Japan")
        Manufacturer.objects.create(name="Audi", country="Germany")
        Car.objects.create(model="Camry", manufacturer=toyota)
        Car.objects.create(model="Corolla", manufacturer=toyota)

    def setUp(self):
        self.client.force_login(self.user)

    def search(self, page, **params):
        return self.client.get(reverse(f"taxi:{page}-list"), params)

    def assert_found(self, response, field, expected):
        found = [getattr(obj, field) for obj in response.context["page_obj"]]
        self.assertCountEqual(found, expected)

    def test_search_drivers_by_username(self):
        response = self.search("driver", username="JOHN")
        self.assert_found(response, "username", ["john.smith", "johnny"])

    def test_search_cars_by_model(self):
        response = self.search("car", model="cam")
        self.assert_found(response, "model", ["Camry"])

    def test_cars_are_not_searched_by_manufacturer(self):
        response = self.search("car", model="toyota")
        self.assert_found(response, "model", [])

    def test_search_manufacturers_by_name(self):
        response = self.search("manufacturer", name="toy")
        self.assert_found(response, "name", ["Toyota"])

    def test_empty_search_returns_everything(self):
        response = self.search("car", model="")
        self.assert_found(response, "model", ["Camry", "Corolla"])

    def test_search_without_matches(self):
        response = self.search("manufacturer", name="unknown")
        self.assertEqual(response.status_code, 200)
        self.assert_found(response, "name", [])

    def test_search_form_keeps_entered_value(self):
        response = self.search("driver", username="alice")
        self.assertEqual(
            response.context["search_form"]["username"].value(), "alice"
        )
        self.assertContains(response, 'value="alice"')


class SearchPaginationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="user",
            password="test12345",
            license_number="AAA00001",
        )
        for number in range(7):
            Manufacturer.objects.create(
                name=f"A&B {number}", country="Germany"
            )
        Manufacturer.objects.create(name="Toyota", country="Japan")

    def setUp(self):
        self.client.force_login(self.user)
        self.url = reverse("taxi:manufacturer-list")

    def test_pagination_links_keep_search_query(self):
        response = self.client.get(self.url, {"name": "A&B"})
        self.assertEqual(len(response.context["page_obj"]), 5)
        self.assertContains(response, "?name=A%26B&amp;page=2")

        response = self.client.get(self.url, {"name": "A&B", "page": 2})
        self.assertEqual(len(response.context["page_obj"]), 2)
        self.assertContains(response, "?name=A%26B&amp;page=1")
