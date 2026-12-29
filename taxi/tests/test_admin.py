from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class DriverAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(
            username="admin",
            password="test-password",
            license_number="ADM00000",
        )
        cls.driver = get_user_model().objects.create_user(
            username="driver", license_number="DRV12345"
        )

    def setUp(self):
        self.client.force_login(self.admin)

    def assert_form_has_fields(self, response, *names):
        form = response.context["adminform"].form
        for name in names:
            with self.subTest(field=name):
                self.assertIn(name, form.fields)

    def test_license_number_is_listed(self):
        response = self.client.get(reverse("admin:taxi_driver_changelist"))

        self.assertContains(response, "DRV12345")

    def test_change_page_has_license_number(self):
        response = self.client.get(
            reverse("admin:taxi_driver_change", args=[self.driver.pk])
        )

        self.assert_form_has_fields(response, "license_number")

    def test_add_page_has_additional_fields(self):
        response = self.client.get(reverse("admin:taxi_driver_add"))

        self.assert_form_has_fields(
            response, "license_number", "first_name", "last_name"
        )

    def test_car_drivers_are_optional(self):
        response = self.client.get(reverse("admin:taxi_car_add"))

        form = response.context["adminform"].form
        self.assertFalse(form.fields["drivers"].required)
