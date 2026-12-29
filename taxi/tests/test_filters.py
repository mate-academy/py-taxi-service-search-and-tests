from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from taxi.models import Manufacturer, Car
from taxi.forms import (
    ManufacturerSearchForm,
    CarSearchForm,
    DriverSearchForm,
)


class ManufacturerSearchFormTest(TestCase):
    def setUp(self):
        Manufacturer.objects.create(name="Xiaomi Yangwang U7", country="China")
        Manufacturer.objects.create(name="BYD SeaLion", country="China")

        self.user = get_user_model().objects.create_user(
            username="test",
            password="test123",
            license_number="ABC12345",
        )
        self.client.force_login(self.user)

    def test_form_valid_data(self):
        form = ManufacturerSearchForm(data={"name": "Xiaomi"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["name"], "Xiaomi")

    def test_view_filter_results(self):
        url = reverse("taxi:manufacturer-list")
        response = self.client.get(url, {"name": "Xiaomi"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Xiaomi Yangwang U7")
        self.assertNotContains(response, "BYD SeaLion")


class CarSearchFormTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="test",
            password="test123",
            license_number="ABC12345",
        )
        self.client.force_login(self.user)

    def test_form_valid_data(self):
        form = CarSearchForm(data={"model": "Yangwang"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["model"], "Yangwang")

    def test_view_filter_results(self):
        xiaomi = Manufacturer.objects.create(name="Xiaomi", country="China")
        byd = Manufacturer.objects.create(name="BYD", country="China")

        yangwang = Car.objects.create(model="Yangwang U7", manufacturer=xiaomi)
        sealion = Car.objects.create(model="SeaLion", manufacturer=byd)

        url = reverse("taxi:car-list")
        response = self.client.get(url, {"model": "Yangwang"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, yangwang.model)
        self.assertNotContains(response, sealion.model)


class DriverSearchFormTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="test",
            password="test123",
            license_number="ABC12345",
        )
        self.client.force_login(self.user)

    def test_form_valid_data(self):
        form = DriverSearchForm(data={"username": "test"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["username"], "test")

    def test_view_filter_results(self):
        self.test1 = get_user_model().objects.create_user(
            username="test1",
            password="test123",
            license_number="ABC12344",
        )
        self.test2 = get_user_model().objects.create_user(
            username="test2",
            password="test456",
            license_number="ABC12346",
        )

        url = reverse("taxi:driver-list")
        response = self.client.get(url, {"username": "test1"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.test1.username)
        self.assertNotContains(response, self.test2.username)
