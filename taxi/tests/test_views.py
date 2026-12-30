from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class PublicViewTests(TestCase):
    def test_login_required(self):
        for name in ("index", "driver-list", "car-list", "manufacturer-list"):
            with self.subTest(page=name):
                url = reverse(f"taxi:{name}")
                response = self.client.get(url)
                self.assertRedirects(
                    response, f"{reverse('login')}?next={url}"
                )


class PrivateViewTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="john_smith",
            password="Test12345!",
            license_number="ABC12345",
        )
        get_user_model().objects.create_user(
            username="bob",
            password="Test12345!",
            license_number="DEF12345",
        )
        self.toyota = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        bmw = Manufacturer.objects.create(name="BMW", country="Germany")
        self.corolla = Car.objects.create(
            model="Corolla", manufacturer=self.toyota
        )
        Car.objects.create(model="X5", manufacturer=bmw)
        self.client.force_login(self.user)

    def test_home_page_counts(self):
        self.client.get(reverse("taxi:index"))
        response = self.client.get(reverse("taxi:index"))
        self.assertEqual(response.context["num_drivers"], 2)
        self.assertEqual(response.context["num_cars"], 2)
        self.assertEqual(response.context["num_manufacturers"], 2)
        self.assertEqual(response.context["num_visits"], 2)

    def test_toggle_assign_to_car(self):
        url = reverse("taxi:toggle-car-assign", args=[self.corolla.pk])

        self.client.get(url)
        self.assertIn(self.corolla, self.user.cars.all())

        self.client.get(url)
        self.assertNotIn(self.corolla, self.user.cars.all())

    def test_search(self):
        searches = (
            ("driver-list", "username", "JOHN", self.user),
            ("car-list", "model", "coro", self.corolla),
            ("manufacturer-list", "name", "toy", self.toyota),
        )
        for page, field, value, expected in searches:
            with self.subTest(page=page):
                url = reverse(f"taxi:{page}")

                response = self.client.get(url, {field: value})
                self.assertEqual(
                    list(response.context["object_list"]), [expected]
                )
                self.assertContains(response, f'value="{value}"')

                response = self.client.get(url, {field: ""})
                self.assertEqual(len(response.context["object_list"]), 2)

    def test_pagination_keeps_search(self):
        for number in range(6):
            Car.objects.create(
                model=f"Camry {number}", manufacturer=self.toyota
            )
        response = self.client.get(
            reverse("taxi:car-list"), {"model": "camry"}
        )
        self.assertEqual(len(response.context["object_list"]), 5)
        self.assertContains(response, "?model=camry&amp;page=2")
