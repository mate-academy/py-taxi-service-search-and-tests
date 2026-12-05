from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class DriverModelTests(TestCase):
    def test_absolute_url_opens_the_driver_detail_route(self):
        driver = get_user_model().objects.create_user(
            username="alice",
            license_number="ALI12345",
        )
        self.assertEqual(
            driver.get_absolute_url(),
            reverse("taxi:driver-detail", kwargs={"pk": driver.pk}),
        )
