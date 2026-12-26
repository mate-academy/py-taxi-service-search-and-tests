from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Car, Driver, Manufacturer


class ListViewTest(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username="testuser",
            email="testuser@test.com",
            password="1234567890"
        )
        self.client.force_login(self.user)
        driver = Driver.objects.create(
            username="testdriver",
            email="",
            password="",
            license_number="blah"
        )
        driver2 = Driver.objects.create(
            username="tesutodoraiba555",
            email="",
            password="",
            license_number="blah555"
        )
        manufacturer = Manufacturer.objects.create(
            name="Toyota Corporation",
            country="Japan"
        )
        manufacturer2 = Manufacturer.objects.create(
            name="Skoda",
            country="Japan"
        )
        car = Car.objects.create(
            model="Toyota",
            manufacturer=manufacturer
        )
        car.drivers.set([driver])
        car2 = Car.objects.create(
            model="Mitsubishi",
            manufacturer=manufacturer2
        )
        car2.drivers.set([driver2])

    def test_car_get_queryset(self):
        request = self.client.get("/cars/", {"cars": "Toyota"})
        self.assertContains(request, "Toyota")
        self.assertNotContains(request, "Mitsubishi")
        empty_request = self.client.get("/cars/", {"cars": ""})
        self.assertContains(empty_request, "Toyota")
        self.assertContains(empty_request, "Mitsubishi")

    def test_driver_get_queryset(self):
        request = self.client.get("/drivers/", {"driver": "testdriver"})
        self.assertContains(request, "testdriver")
        self.assertNotContains(request, "tesutodoraiba555")
        empty_request = self.client.get("/drivers/", {"driver": ""})
        self.assertContains(empty_request, "testdriver")
        self.assertContains(empty_request, "tesutodoraiba555")

    def test_manufacturer_get_queryset(self):
        request = self.client.get(
            "/manufacturers/",
            {"manufacturer": "Toyota Corporation"}
        )
        self.assertContains(request, "Toyota Corporation")
        self.assertNotContains(request, "Skoda")
        empty_request = self.client.get(
            "/manufacturers/",
            {"manufacturer": ""}
        )
        self.assertContains(empty_request, "Toyota Corporation")
        self.assertContains(empty_request, "Skoda")
