from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class SearchTestCase(TestCase):
    def setUp(self) -> None:
        user_model = get_user_model()
        self.driver_ivan = user_model.objects.create_user(
            username="ivan_driver",
            password="StrongPassword123!",
            license_number="ABC12345",
        )
        self.driver_petro = user_model.objects.create_user(
            username="petro_rider",
            password="StrongPassword123!",
            license_number="DEF67890",
        )
        self.client.force_login(self.driver_ivan)

        self.toyota = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        self.ford = Manufacturer.objects.create(name="Ford", country="USA")

        self.camry = Car.objects.create(
            model="Camry", manufacturer=self.toyota
        )
        self.focus = Car.objects.create(model="Focus", manufacturer=self.ford)


class DriverSearchTest(SearchTestCase):
    url = reverse("taxi:driver-list")

    def test_no_query_returns_all(self) -> None:
        response = self.client.get(self.url)
        self.assertEqual(len(response.context["driver_list"]), 2)

    def test_empty_query_returns_all(self) -> None:
        response = self.client.get(self.url, {"username": ""})
        self.assertEqual(len(response.context["driver_list"]), 2)

    def test_partial_match(self) -> None:
        response = self.client.get(self.url, {"username": "ivan"})
        self.assertEqual(
            list(response.context["driver_list"]), [self.driver_ivan]
        )

    def test_case_insensitive(self) -> None:
        response = self.client.get(self.url, {"username": "PETRO"})
        self.assertEqual(
            list(response.context["driver_list"]), [self.driver_petro]
        )

    def test_matches_several(self) -> None:
        response = self.client.get(self.url, {"username": "r"})
        self.assertEqual(len(response.context["driver_list"]), 2)

    def test_no_results(self) -> None:
        response = self.client.get(self.url, {"username": "nobody"})
        self.assertEqual(len(response.context["driver_list"]), 0)
        self.assertContains(response, "No drivers found.")

    def test_searches_only_by_username(self) -> None:
        # license number must not be matched
        response = self.client.get(self.url, {"username": "ABC12345"})
        self.assertEqual(len(response.context["driver_list"]), 0)

    def test_form_keeps_query(self) -> None:
        response = self.client.get(self.url, {"username": "ivan"})
        self.assertEqual(
            response.context["search_form"].initial["username"], "ivan"
        )
        self.assertContains(response, 'value="ivan"')


class CarSearchTest(SearchTestCase):
    url = reverse("taxi:car-list")

    def test_no_query_returns_all(self) -> None:
        response = self.client.get(self.url)
        self.assertEqual(len(response.context["car_list"]), 2)

    def test_partial_match(self) -> None:
        response = self.client.get(self.url, {"model": "Cam"})
        self.assertEqual(list(response.context["car_list"]), [self.camry])

    def test_case_insensitive(self) -> None:
        response = self.client.get(self.url, {"model": "fOcUs"})
        self.assertEqual(list(response.context["car_list"]), [self.focus])

    def test_no_results(self) -> None:
        response = self.client.get(self.url, {"model": "Tesla"})
        self.assertEqual(len(response.context["car_list"]), 0)
        self.assertContains(response, "No cars found.")

    def test_searches_only_by_model(self) -> None:
        # manufacturer name must not be matched
        response = self.client.get(self.url, {"model": "Toyota"})
        self.assertEqual(len(response.context["car_list"]), 0)

    def test_form_keeps_query(self) -> None:
        response = self.client.get(self.url, {"model": "Cam"})
        self.assertContains(response, 'value="Cam"')


class ManufacturerSearchTest(SearchTestCase):
    url = reverse("taxi:manufacturer-list")

    def test_no_query_returns_all(self) -> None:
        response = self.client.get(self.url)
        self.assertEqual(len(response.context["manufacturer_list"]), 2)

    def test_partial_match(self) -> None:
        response = self.client.get(self.url, {"name": "Toy"})
        self.assertEqual(
            list(response.context["manufacturer_list"]), [self.toyota]
        )

    def test_case_insensitive(self) -> None:
        response = self.client.get(self.url, {"name": "FORD"})
        self.assertEqual(
            list(response.context["manufacturer_list"]), [self.ford]
        )

    def test_no_results(self) -> None:
        response = self.client.get(self.url, {"name": "BMW"})
        self.assertEqual(len(response.context["manufacturer_list"]), 0)
        self.assertContains(response, "No manufacturers found.")

    def test_searches_only_by_name(self) -> None:
        # country must not be matched
        response = self.client.get(self.url, {"name": "Japan"})
        self.assertEqual(len(response.context["manufacturer_list"]), 0)

    def test_form_keeps_query(self) -> None:
        response = self.client.get(self.url, {"name": "Toy"})
        self.assertContains(response, 'value="Toy"')


class SearchPaginationTest(SearchTestCase):
    def test_pagination_keeps_search_query(self) -> None:
        for i in range(7):
            Car.objects.create(
                model=f"Corolla{i}", manufacturer=self.toyota
            )
        url = reverse("taxi:car-list")

        response = self.client.get(url, {"model": "Corolla"})
        self.assertEqual(len(response.context["car_list"]), 5)
        self.assertContains(response, "?model=Corolla&page=2")

        response = self.client.get(url, {"model": "Corolla", "page": 2})
        self.assertEqual(len(response.context["car_list"]), 2)
        self.assertContains(response, "?model=Corolla&page=1")

    def test_special_characters_are_escaped_in_pagination(self) -> None:
        for i in range(6):
            Car.objects.create(model=f"A&B {i}", manufacturer=self.toyota)
        response = self.client.get(reverse("taxi:car-list"), {"model": "A&B"})
        self.assertContains(response, "?model=A%26B&page=2")
