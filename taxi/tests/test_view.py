from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class DriverTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(
            username="test_admin", password="12345"
        )

    def test_login_required(self):
        res = self.client.get(reverse("taxi:driver-list"))
        self.assertNotEqual(res.status_code, 200)

        self.client.force_login(self.user)
        res2 = self.client.get(reverse("taxi:driver-list"))
        self.assertEqual(res2.status_code, 200)


class CarTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(
            username="test_admin", password="12345"
        )

    def test_login_required(self):
        res = self.client.get(reverse("taxi:car-list"))
        self.assertNotEqual(res.status_code, 200)

        self.client.force_login(self.user)
        res2 = self.client.get(reverse("taxi:car-list"))
        self.assertEqual(res2.status_code, 200)


class ManufacturerTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(
            username="test_admin", password="12345"
        )

    def test_login_required(self):
        res = self.client.get(reverse("taxi:manufacturer-list"))
        self.assertNotEqual(res.status_code, 200)

        self.client.force_login(self.user)
        res2 = self.client.get(reverse("taxi:manufacturer-list"))
        self.assertEqual(res2.status_code, 200)
