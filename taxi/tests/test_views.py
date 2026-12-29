from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class ViewTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="admin",
            password="test-password",
            license_number="ADM00000",
        )
        cls.other = get_user_model().objects.create_user(
            username="other",
            password="test-password",
            license_number="OTH00000",
        )
        cls.manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        cls.car = Car.objects.create(
            model="Camry", manufacturer=cls.manufacturer
        )
        cls.car.drivers.add(cls.other)

    def setUp(self):
        self.client.force_login(self.user)


class LoginRequiredTests(ViewTestCase):
    def setUp(self):
        pass

    def test_anonymous_user_is_redirected_to_login(self):
        urls = [
            reverse("taxi:index"),
            reverse("taxi:manufacturer-list"),
            reverse("taxi:manufacturer-create"),
            reverse("taxi:manufacturer-update", args=[self.manufacturer.pk]),
            reverse("taxi:manufacturer-delete", args=[self.manufacturer.pk]),
            reverse("taxi:car-list"),
            reverse("taxi:car-detail", args=[self.car.pk]),
            reverse("taxi:car-create"),
            reverse("taxi:car-update", args=[self.car.pk]),
            reverse("taxi:car-delete", args=[self.car.pk]),
            reverse("taxi:toggle-car-assign", args=[self.car.pk]),
            reverse("taxi:driver-list"),
            reverse("taxi:driver-detail", args=[self.other.pk]),
            reverse("taxi:driver-create"),
            reverse("taxi:driver-update", args=[self.other.pk]),
            reverse("taxi:driver-delete", args=[self.other.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)

                self.assertRedirects(
                    response,
                    f"{reverse('login')}?next={url}",
                    fetch_redirect_response=False,
                )

    def test_anonymous_toggle_changes_nothing(self):
        self.client.get(
            reverse("taxi:toggle-car-assign", args=[self.car.pk])
        )

        self.assertQuerySetEqual(self.car.drivers.all(), [self.other])


class IndexTests(ViewTestCase):
    def test_counts(self):
        response = self.client.get(reverse("taxi:index"))

        self.assertEqual(response.context["num_drivers"], 2)
        self.assertEqual(response.context["num_cars"], 1)
        self.assertEqual(response.context["num_manufacturers"], 1)

    def test_visits_are_counted(self):
        first = self.client.get(reverse("taxi:index"))
        second = self.client.get(reverse("taxi:index"))

        self.assertEqual(first.context["num_visits"], 1)
        self.assertEqual(second.context["num_visits"], 2)


class ToggleAssignTests(ViewTestCase):
    def toggle(self):
        return self.client.get(
            reverse("taxi:toggle-car-assign", args=[self.car.pk])
        )

    def test_assigns_and_removes_current_user(self):
        self.toggle()
        self.assertCountEqual(self.car.drivers.all(), [self.user, self.other])

        self.toggle()
        self.assertQuerySetEqual(self.car.drivers.all(), [self.other])

    def test_redirects_to_car_detail(self):
        self.assertRedirects(
            self.toggle(), reverse("taxi:car-detail", args=[self.car.pk])
        )

    def test_missing_car_returns_404(self):
        response = self.client.get(
            reverse("taxi:toggle-car-assign", args=[self.car.pk + 1])
        )

        self.assertEqual(response.status_code, 404)
        self.assertQuerySetEqual(self.user.cars.all(), [])


class CarWithoutDriversTests(ViewTestCase):
    def test_car_can_be_updated_without_drivers(self):
        response = self.client.post(
            reverse("taxi:car-update", args=[self.car.pk]),
            {"model": "Corolla", "manufacturer": self.manufacturer.pk},
        )

        self.assertRedirects(response, reverse("taxi:car-list"))
        self.car.refresh_from_db()
        self.assertEqual(self.car.model, "Corolla")
        self.assertQuerySetEqual(self.car.drivers.all(), [])


class DriverChangeTests(ViewTestCase):
    def create_driver(self, license_number):
        return self.client.post(
            reverse("taxi:driver-create"),
            {
                "username": "new_driver",
                "password1": "Str0ng-pass-phrase",
                "password2": "Str0ng-pass-phrase",
                "license_number": license_number,
                "first_name": "New",
                "last_name": "Driver",
            },
        )

    def update_license(self, license_number):
        return self.client.post(
            reverse("taxi:driver-update", args=[self.other.pk]),
            {"license_number": license_number},
        )

    def test_create_driver(self):
        response = self.create_driver("NEW12345")

        driver = get_user_model().objects.get(username="new_driver")
        self.assertEqual(driver.license_number, "NEW12345")
        self.assertRedirects(response, driver.get_absolute_url())

    def test_invalid_license_creates_no_driver(self):
        response = self.create_driver("bad")

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            get_user_model().objects.filter(username="new_driver").exists()
        )

    def test_update_license(self):
        response = self.update_license("UPD12345")

        self.other.refresh_from_db()
        self.assertEqual(self.other.license_number, "UPD12345")
        self.assertRedirects(response, reverse("taxi:driver-list"))

    def test_invalid_license_is_not_saved(self):
        response = self.update_license("bad")

        self.assertEqual(response.status_code, 200)
        self.other.refresh_from_db()
        self.assertEqual(self.other.license_number, "OTH00000")

    def test_delete_driver_redirects_to_driver_list(self):
        response = self.client.post(
            reverse("taxi:driver-delete", args=[self.other.pk])
        )

        self.assertRedirects(response, reverse("taxi:driver-list"))
        self.assertFalse(
            get_user_model().objects.filter(pk=self.other.pk).exists()
        )


class TemplateTests(ViewTestCase):
    def test_car_detail_assign_button_follows_assignment(self):
        url = reverse("taxi:car-detail", args=[self.car.pk])

        response = self.client.get(url)
        self.assertContains(response, "Assign me")
        self.assertNotContains(response, "Delete me")

        self.car.drivers.add(self.user)
        response = self.client.get(url)
        self.assertContains(response, "Delete me")
        self.assertNotContains(response, "Assign me")

    def test_driver_list_marks_only_current_user(self):
        response = self.client.get(reverse("taxi:driver-list"))

        self.assertContains(response, self.other.get_absolute_url())
        self.assertContains(response, "(Me)", count=1)
        self.assertContains(response, "admin  (Me)")


class PaginationTests(ViewTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        for number in reversed(range(5)):
            Car.objects.create(
                model=f"Model {number}", manufacturer=cls.manufacturer
            )
        for number in range(4):
            get_user_model().objects.create_user(
                username=f"driver{number}",
                license_number=f"PAG0000{number}",
            )

    def test_lists_show_five_per_page(self):
        for name, context_name in (
            ("taxi:car-list", "car_list"),
            ("taxi:driver-list", "driver_list"),
        ):
            with self.subTest(name=name):
                response = self.client.get(reverse(name))

                self.assertEqual(len(response.context[context_name]), 5)

    def test_pages_follow_the_ordering(self):
        for name, context_name, attribute, expected in (
            (
                "taxi:car-list",
                "car_list",
                "model",
                ["Camry"] + [f"Model {number}" for number in range(5)],
            ),
            (
                "taxi:driver-list",
                "driver_list",
                "username",
                ["admin"]
                + [f"driver{number}" for number in range(4)]
                + ["other"],
            ),
        ):
            with self.subTest(name=name):
                found = []
                for page in (1, 2):
                    response = self.client.get(reverse(name), {"page": page})
                    found += [
                        getattr(item, attribute)
                        for item in response.context[context_name]
                    ]

                self.assertEqual(found, expected)


class EmptyStateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="admin",
            password="test-password",
            license_number="ADM00000",
        )

    def setUp(self):
        self.client.force_login(self.user)

    def create_car(self):
        manufacturer = Manufacturer.objects.create(
            name="Toyota", country="Japan"
        )
        return Car.objects.create(model="Camry", manufacturer=manufacturer)

    def test_index_with_no_cars_or_manufacturers(self):
        response = self.client.get(reverse("taxi:index"))

        self.assertEqual(response.context["num_cars"], 0)
        self.assertEqual(response.context["num_manufacturers"], 0)

    def test_empty_lists(self):
        for name, message in (
            ("taxi:car-list", "There are no cars in taxi"),
            (
                "taxi:manufacturer-list",
                "There are no manufacturers in the service.",
            ),
        ):
            with self.subTest(name=name):
                response = self.client.get(reverse(name))

                self.assertContains(response, message)
                self.assertFalse(response.context["is_paginated"])

    def test_driver_without_cars(self):
        response = self.client.get(self.user.get_absolute_url())

        self.assertContains(response, "No cars!")

    def test_car_without_drivers(self):
        car = self.create_car()

        response = self.client.get(
            reverse("taxi:car-detail", args=[car.pk])
        )

        self.assertQuerySetEqual(response.context["car"].drivers.all(), [])
        self.assertContains(response, "Assign me")

    def test_exactly_one_full_page_is_not_paginated(self):
        for number in range(5):
            Manufacturer.objects.create(
                name=f"Manufacturer {number}", country="Country"
            )

        response = self.client.get(reverse("taxi:manufacturer-list"))

        self.assertEqual(len(response.context["manufacturer_list"]), 5)
        self.assertFalse(response.context["is_paginated"])

    def test_too_long_search_is_ignored(self):
        self.create_car()
        for name, parameter, limit, context_name in (
            ("taxi:car-list", "model", 255, "car_list"),
            ("taxi:manufacturer-list", "name", 255, "manufacturer_list"),
            ("taxi:driver-list", "username", 150, "driver_list"),
        ):
            with self.subTest(name=name):
                response = self.client.get(
                    reverse(name), {parameter: "x" * (limit + 1)}
                )

                self.assertEqual(len(response.context[context_name]), 1)
