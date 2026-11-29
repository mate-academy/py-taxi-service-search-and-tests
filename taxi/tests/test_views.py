from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer

INDEX_URL = reverse("taxi:index")
MANUFACTURER_LIST_URL = reverse("taxi:manufacturer-list")
CAR_LIST_URL = reverse("taxi:car-list")
DRIVER_LIST_URL = reverse("taxi:driver-list")


class PublicViewsTests(TestCase):
    def test_pages_require_login(self) -> None:
        for url in (
            INDEX_URL,
            MANUFACTURER_LIST_URL,
            CAR_LIST_URL,
            DRIVER_LIST_URL,
        ):
            with self.subTest(url=url):
                response = self.client.get(url)

                self.assertEqual(response.status_code, 302)
                self.assertIn(reverse("login"), response.url)


class PrivateViewsTests(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username="test.user",
            password="test12345",
            license_number="TST12345",
        )
        self.client.force_login(self.user)
        self.manufacturer = Manufacturer.objects.create(
            name="Toyota",
            country="Japan",
        )
        self.car = Car.objects.create(
            model="Corolla",
            manufacturer=self.manufacturer,
        )

    def test_index_shows_counts_and_visits(self) -> None:
        response = self.client.get(INDEX_URL)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["num_drivers"], 1)
        self.assertEqual(response.context["num_cars"], 1)
        self.assertEqual(response.context["num_manufacturers"], 1)
        self.assertEqual(response.context["num_visits"], 1)

        response = self.client.get(INDEX_URL)
        self.assertEqual(response.context["num_visits"], 2)

    def test_list_pages_use_correct_templates(self) -> None:
        pages = (
            (MANUFACTURER_LIST_URL, "taxi/manufacturer_list.html"),
            (CAR_LIST_URL, "taxi/car_list.html"),
            (DRIVER_LIST_URL, "taxi/driver_list.html"),
        )
        for url, template in pages:
            with self.subTest(url=url):
                response = self.client.get(url)

                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template)

    def test_create_driver(self) -> None:
        form_data = {
            "username": "new.driver",
            "password1": "Strong-pass-123",
            "password2": "Strong-pass-123",
            "license_number": "NEW12345",
            "first_name": "New",
            "last_name": "Driver",
        }
        response = self.client.post(reverse("taxi:driver-create"), form_data)
        new_driver = get_user_model().objects.get(username="new.driver")

        self.assertRedirects(response, new_driver.get_absolute_url())
        self.assertEqual(new_driver.license_number, "NEW12345")

    def test_update_driver_license_with_invalid_value(self) -> None:
        response = self.client.post(
            reverse("taxi:driver-update", kwargs={"pk": self.user.pk}),
            {"license_number": "wrong"},
        )
        self.user.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.user.license_number, "TST12345")

    def test_delete_driver_redirects_to_driver_list(self) -> None:
        driver = get_user_model().objects.create_user(
            username="to.delete",
            password="test12345",
            license_number="DEL12345",
        )
        response = self.client.post(
            reverse("taxi:driver-delete", kwargs={"pk": driver.pk})
        )

        self.assertRedirects(response, DRIVER_LIST_URL)
        self.assertFalse(
            get_user_model().objects.filter(pk=driver.pk).exists()
        )

    def test_toggle_assign_to_car(self) -> None:
        url = reverse("taxi:toggle-car-assign", kwargs={"pk": self.car.pk})

        response = self.client.get(url)
        self.assertRedirects(
            response,
            reverse("taxi:car-detail", kwargs={"pk": self.car.pk}),
        )
        self.assertIn(self.car, self.user.cars.all())

        self.client.get(url)
        self.assertNotIn(self.car, self.user.cars.all())
