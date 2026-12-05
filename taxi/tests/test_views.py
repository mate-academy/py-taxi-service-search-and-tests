from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer

MANUFACTURER_LIST_URL = reverse("taxi:manufacturer-list")
CAR_LIST_URL = reverse("taxi:car-list")
DRIVER_LIST_URL = reverse("taxi:driver-list")
INDEX_URL = reverse("taxi:index")


class PublicAccessTests(TestCase):
    def test_login_required(self):
        for url in (
            INDEX_URL,
            MANUFACTURER_LIST_URL,
            CAR_LIST_URL,
            DRIVER_LIST_URL,
        ):
            response = self.client.get(url)
            self.assertNotEqual(response.status_code, 200)
            self.assertIn(reverse("login"), response.url)


class PrivateViewsBase(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="admin.user",
            password="test12345",
            license_number="ADM12345",
        )
        self.client.force_login(self.user)


class IndexViewTests(PrivateViewsBase):
    def test_visit_counter_increases(self):
        for expected_visits in (1, 2, 3):
            response = self.client.get(INDEX_URL)
            self.assertEqual(
                response.context["num_visits"], expected_visits
            )


class ManufacturerSearchTests(PrivateViewsBase):
    def setUp(self):
        super().setUp()
        Manufacturer.objects.create(name="BMW", country="Germany")
        Manufacturer.objects.create(name="Audi", country="Germany")
        Manufacturer.objects.create(name="Toyota", country="Japan")

    def test_list_without_search_shows_all(self):
        response = self.client.get(MANUFACTURER_LIST_URL)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["manufacturer_list"]), 3)
        self.assertTemplateUsed(response, "taxi/manufacturer_list.html")

    def test_search_by_name(self):
        response = self.client.get(MANUFACTURER_LIST_URL, {"name": "bm"})
        names = [
            manufacturer.name
            for manufacturer in response.context["manufacturer_list"]
        ]
        self.assertEqual(names, ["BMW"])

    def test_search_without_matches(self):
        response = self.client.get(MANUFACTURER_LIST_URL, {"name": "xyz"})
        self.assertEqual(len(response.context["manufacturer_list"]), 0)

    def test_search_form_keeps_query(self):
        response = self.client.get(MANUFACTURER_LIST_URL, {"name": "Au"})
        self.assertEqual(
            response.context["search_form"].initial["name"], "Au"
        )


class CarSearchTests(PrivateViewsBase):
    def setUp(self):
        super().setUp()
        manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        Car.objects.create(model="Camry", manufacturer=manufacturer)
        Car.objects.create(model="Corolla", manufacturer=manufacturer)
        Car.objects.create(model="Supra", manufacturer=manufacturer)

    def test_search_by_model(self):
        response = self.client.get(CAR_LIST_URL, {"model": "co"})
        models = sorted(car.model for car in response.context["car_list"])
        self.assertEqual(models, ["Corolla"])

    def test_search_is_case_insensitive(self):
        response = self.client.get(CAR_LIST_URL, {"model": "CAMRY"})
        self.assertEqual(len(response.context["car_list"]), 1)

    def test_empty_search_shows_all(self):
        response = self.client.get(CAR_LIST_URL, {"model": ""})
        self.assertEqual(len(response.context["car_list"]), 3)


class DriverSearchTests(PrivateViewsBase):
    def setUp(self):
        super().setUp()
        get_user_model().objects.create_user(
            username="john.smith",
            password="test12345",
            license_number="JOH12345",
        )
        get_user_model().objects.create_user(
            username="jane.doe",
            password="test12345",
            license_number="JAN12345",
        )

    def test_search_by_username(self):
        response = self.client.get(DRIVER_LIST_URL, {"username": "john"})
        usernames = [
            driver.username for driver in response.context["driver_list"]
        ]
        self.assertEqual(usernames, ["john.smith"])

    def test_search_matches_several_drivers(self):
        response = self.client.get(DRIVER_LIST_URL, {"username": "j"})
        self.assertEqual(len(response.context["driver_list"]), 2)


class DriverViewsTests(PrivateViewsBase):
    def test_create_driver(self):
        form_data = {
            "username": "new.driver",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
            "first_name": "New",
            "last_name": "Driver",
            "license_number": "NEW12345",
        }
        response = self.client.post(reverse("taxi:driver-create"), form_data)
        self.assertEqual(response.status_code, 302)
        new_driver = get_user_model().objects.get(username="new.driver")
        self.assertEqual(new_driver.license_number, "NEW12345")

    def test_update_license_with_invalid_number(self):
        response = self.client.post(
            reverse("taxi:driver-update", kwargs={"pk": self.user.pk}),
            {"license_number": "bad"},
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.license_number, "ADM12345")

    def test_delete_driver(self):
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


class ToggleAssignToCarTests(PrivateViewsBase):
    def setUp(self):
        super().setUp()
        manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        self.car = Car.objects.create(
            model="Camry", manufacturer=manufacturer
        )
        self.url = reverse(
            "taxi:toggle-car-assign", kwargs={"pk": self.car.pk}
        )

    def test_assign_and_unassign_current_user(self):
        self.client.post(self.url)
        self.assertIn(self.user, self.car.drivers.all())

        self.client.post(self.url)
        self.assertNotIn(self.user, self.car.drivers.all())

    def test_get_request_is_not_allowed(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 405)
