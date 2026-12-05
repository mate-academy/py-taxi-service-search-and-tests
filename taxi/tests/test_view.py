from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class SearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.user = users.create_user(
            username="tester", license_number="ICE12345"
        )
        cls.driver = users.create_user(
            username="Alice", license_number="ALI12345"
        )
        cls.ford = Manufacturer.objects.create(name="Ford", country="USA")
        cls.toyota = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        cls.focus = Car.objects.create(model="Focus", manufacturer=cls.ford)
        cls.corolla = Car.objects.create(
            model="Corolla", manufacturer=cls.toyota
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_driver_search_matches_username(self):
        response = self.client.get(
            reverse("taxi:driver-list"), {"username": "LICE"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["driver_list"]), [self.driver])

    def test_car_search_matches_model(self):
        response = self.client.get(reverse("taxi:car-list"), {"model": "OCU"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["car_list"]), [self.focus])

    def test_manufacturer_search_matches_name(self):
        response = self.client.get(
            reverse("taxi:manufacturer-list"), {"name": "OYO"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["manufacturer_list"]), [self.toyota]
        )

    def test_empty_search_returns_all_cars(self):
        response = self.client.get(reverse("taxi:car-list"), {"model": ""})
        self.assertEqual(
            list(response.context["car_list"]), [self.focus, self.corolla]
        )

    def test_unmatched_search_returns_no_cars(self):
        response = self.client.get(
            reverse("taxi:car-list"), {"model": "no match"}
        )
        self.assertFalse(response.context["car_list"])

    def test_pagination_keeps_the_search_filter(self):
        matching_cars = [
            Car.objects.create(model=f"Focus {number}", manufacturer=self.ford)
            for number in range(1, 6)
        ]
        url = reverse("taxi:car-list")
        first_page = self.client.get(url, {"model": "FOC"})
        self.assertContains(first_page, 'href="?model=FOC&amp;page=2"')
        second_page = self.client.get(url, {"model": "FOC", "page": 2})
        self.assertEqual(
            list(second_page.context["car_list"]), matching_cars[-1:]
        )
        self.assertContains(second_page, 'href="?model=FOC&amp;page=1"')

    def test_driver_can_join_and_leave_car(self):
        url = reverse("taxi:toggle-car-assign", kwargs={"pk": self.focus.pk})
        detail = reverse("taxi:car-detail", kwargs={"pk": self.focus.pk})
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertFalse(self.focus.drivers.exists())
        self.assertRedirects(self.client.post(url), detail)
        self.assertTrue(self.focus.drivers.filter(pk=self.user.pk).exists())
        self.assertRedirects(self.client.post(url), detail)
        self.assertFalse(self.focus.drivers.exists())

    def test_delete_driver_redirects_to_driver_list(self):
        url = reverse("taxi:driver-delete", kwargs={"pk": self.driver.pk})
        self.assertRedirects(
            self.client.post(url), reverse("taxi:driver-list")
        )
        self.assertFalse(
            get_user_model().objects.filter(pk=self.driver.pk).exists()
        )
