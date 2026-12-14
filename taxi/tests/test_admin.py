from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

from taxi.models import Driver
from taxi.tests.base import BaseTest


class AdminSiteTest(BaseTest):
    def setUp(self):
        super().setUp()
        self.admin_user = get_user_model().objects.create_superuser(
            username="admin", password="Test_Admin1234"
        )
        self.client.force_login(self.admin_user)

    def test_author_pseudonym_listed(self):
        """
        Test that driver's license numbers are
         in list_display on author admin page
        :return:
        """
        url = reverse("admin:taxi_driver_changelist")
        res = self.client.get(url)
        for i, driver in enumerate(self.driver_list):
            with self.subTest(number=i):
                self.assertContains(res, driver.license_number)

    def test_author_detail_pseudonym_listed(self):
        """
        Test that driver's license numbers
         are on driver detail page
        :return:
        """
        for i, driver in enumerate(self.driver_list):
            with self.subTest(number=i):
                url = reverse("admin:taxi_driver_change", args=[driver.id])
                res = self.client.get(url)
                self.assertContains(res, driver.license_number)
