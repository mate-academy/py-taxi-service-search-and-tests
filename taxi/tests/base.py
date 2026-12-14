from django.contrib.auth import get_user_model
from django.test import TestCase

from taxi.models import Car, Manufacturer


class BaseTest(TestCase):
    def setUp(self):
        super().setUp()

        self.manufacturer_list: list[Manufacturer] = [
            Manufacturer.objects.create(
                name=f"test{i}",
                country=f"country{i}",
            )
            for i in range(10)
        ]

        self.driver_list: list = [
            get_user_model().objects.create_user(
                username=f"test{i}",
                password=f"Tes{i}tinG_5",
                first_name=f"First{i}",
                last_name=f"First{i}",
                license_number=f"UTA1234{i}",
            )
            for i in range(5)
        ]

        self.car_list: list[Car] = [
            Car.objects.create(
                model=f"test{i}",
                manufacturer=self.manufacturer_list[i],
            )
            for i in range(5)
        ]
        [
            self.car_list[i].drivers.set([self.driver_list[i]])
            for i in range(len(self.car_list))
        ]
