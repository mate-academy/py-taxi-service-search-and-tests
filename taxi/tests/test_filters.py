from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from taxi.models import Manufacturer
from taxi.forms import ManufacturerSearchForm


class ManufacturerSearchFormTest(TestCase):
    def setUp(self):
        Manufacturer.objects.create(name="Xiaomi Yangwang U7", country="China")
        Manufacturer.objects.create(name="BYD", country="China")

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
