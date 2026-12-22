from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer

LIST_URLS = {
    "driver": reverse("taxi:driver-list"),
    "car": reverse("taxi:car-list"),
    "manufacturer": reverse("taxi:manufacturer-list"),
}


class LoginRequiredTests(TestCase):
    def test_pages_redirect_anonymous_user_to_login(self):
        urls = [
            reverse("taxi:index"),
            *LIST_URLS.values(),
            reverse("taxi:driver-create"),
            reverse("taxi:car-create"),
            reverse("taxi:manufacturer-create"),
            reverse("taxi:driver-detail", args=[1]),
            reverse("taxi:car-detail", args=[1]),
            reverse("taxi:toggle-car-assign", args=[1]),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(
                    response, f"{reverse('login')}?next={url}"
                )


class PrivateViewTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="admin.user",
            password="test12345",
            license_number="ADM12345",
        )
        cls.manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        cls.car = Car.objects.create(
            model="Camry", manufacturer=cls.manufacturer
        )

    def setUp(self):
        self.client.force_login(self.user)


class IndexViewTests(PrivateViewTestCase):
    def test_index_shows_counts(self):
        response = self.client.get(reverse("taxi:index"))
        self.assertTemplateUsed(response, "taxi/index.html")
        self.assertEqual(response.context["num_drivers"], 1)
        self.assertEqual(response.context["num_cars"], 1)
        self.assertEqual(response.context["num_manufacturers"], 1)

    def test_index_counts_visits(self):
        self.client.get(reverse("taxi:index"))
        response = self.client.get(reverse("taxi:index"))
        self.assertEqual(response.context["num_visits"], 2)


class DriverViewTests(PrivateViewTestCase):
    def test_create_driver(self):
        response = self.client.post(
            reverse("taxi:driver-create"),
            {
                "username": "new_driver",
                "password1": "Str0ngPass!42",
                "password2": "Str0ngPass!42",
                "first_name": "Test",
                "last_name": "Driver",
                "license_number": "NEW12345",
            },
        )
        driver = get_user_model().objects.get(username="new_driver")
        self.assertRedirects(response, driver.get_absolute_url())
        self.assertEqual(driver.license_number, "NEW12345")

    def test_update_license_number(self):
        response = self.client.post(
            reverse("taxi:driver-update", args=[self.user.pk]),
            {"license_number": "UPD54321"},
        )
        self.assertRedirects(response, LIST_URLS["driver"])
        self.user.refresh_from_db()
        self.assertEqual(self.user.license_number, "UPD54321")

    def test_delete_driver(self):
        driver = get_user_model().objects.create_user(
            username="to_delete",
            password="test12345",
            license_number="DEL12345",
        )
        response = self.client.post(
            reverse("taxi:driver-delete", args=[driver.pk])
        )
        self.assertRedirects(response, LIST_URLS["driver"])
        self.assertFalse(
            get_user_model().objects.filter(pk=driver.pk).exists()
        )


class ToggleAssignToCarTests(PrivateViewTestCase):
    def test_toggle_assigns_and_unassigns_current_user(self):
        url = reverse("taxi:toggle-car-assign", args=[self.car.pk])

        response = self.client.get(url)
        self.assertRedirects(
            response, reverse("taxi:car-detail", args=[self.car.pk])
        )
        self.assertIn(self.user, self.car.drivers.all())

        self.client.get(url)
        self.assertNotIn(self.user, self.car.drivers.all())
