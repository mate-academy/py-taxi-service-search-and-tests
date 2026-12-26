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
        driver = Driver.objects.create(username="testdriver", email="", password="", license_number="blah")
        driver.save()
        manufacturer = Manufacturer.objects.create(name="Toyota Corporation", country="Japan")
        manufacturer.save()
        car = Car.objects.create(model="Toyota", manufacturer=manufacturer)
        car.drivers.set([driver])
        car.save()

    def test_car_get_queryset(self):
        request = self.client.get("/cars/", {"cars": "Toyota"})
        self.assertContains(request, "Toyota")

    def test_car_get_queryset_false(self):
        request = self.client.get("/cars/", {"cars": "Mitsubishi"})
        self.assertNotContains(request, "Mitsubishi")

    def test_driver_get_queryset(self):
        request = self.client.get("/drivers/", {"driver": "testdriver"})
        self.assertContains(request, "testdriver")

    def test_driver_get_queryset_false(self):
        request = self.client.get("/drivers/", {"driver": "testdriver555"})
        self.assertNotContains(request, "testdriver555")

    def test_manufacturer_get_queryset(self):
        request = self.client.get("/manufacturers/", {"manufacturer": "Toyota Corporation"})
        self.assertContains(request, "Toyota Corporation")

    def test_manufacturer_get_queryset_false(self):
        request = self.client.get("/manufacturers/", {"manufacturer": "Skoda"})
        self.assertNotContains(request, "Skoda")
