from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AdminPanelTest(TestCase):
    def test_driver_list_displays_license_number(self):
        admin = get_user_model().objects.create_superuser(
            username="admin",
            license_number="ADM33333",
        )
        self.client.force_login(admin)
        response = self.client.get(reverse("admin:taxi_driver_changelist"))
        self.assertContains(response, admin.license_number)
