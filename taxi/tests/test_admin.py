from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class DriverAdminTests(TestCase):
    def test_license_number_in_driver_list(self):
        admin_user = get_user_model().objects.create_superuser(
            username="admin",
            password="Test12345!",
            license_number="ADM12345",
        )
        self.client.force_login(admin_user)
        response = self.client.get(reverse("admin:taxi_driver_changelist"))
        self.assertContains(response, "ADM12345")
