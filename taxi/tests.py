from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from taxi.models import Car, Manufacturer


class ModelTest(TestCase):
    def test_manufacturer_str(self):
        manufacturer = Manufacturer.objects.create(
            name="Skoda", country="Czechia")
        driver = get_user_model().objects.create_user(
            username="test",
            password="test12345",
            license_number="ASD12345",
            first_name="Adam",
            last_name="Lolek"
        )
        car = Car.objects.create(model="Octavia", manufacturer=manufacturer)
        car.drivers.set([driver])  # M2M dopiero po utworzeniu auta
        self.assertEqual(
            str(manufacturer),
            f"{manufacturer.name} {manufacturer.country}")
        self.assertEqual(
            str(driver),
            f"{driver.username} ({driver.first_name} {driver.last_name})")
        self.assertEqual(str(car), f"{car.model}")

    def test_user(self):
        user = get_user_model().objects.create_user(
            username="test",
            password="123abcdEF",
            license_number="AWE56789"
        )
        self.assertEqual(user.username, "test")
        self.assertEqual(user.license_number, "AWE56789")
        self.assertTrue(user.check_password("123abcdEF"))


class PublicViewsTest(TestCase):
    def test_check_access_for_loged_out(self):
        res_car_list = self.client.get(reverse("taxi:car-list"))
        self.assertNotEqual(
            res_car_list.status_code,
            200,
            " Car list accessed")

        res_driver_list = self.client.get(reverse("taxi:driver-list"))
        self.assertNotEqual(
            res_driver_list.status_code,
            200,
            msg="Driver list accessed")

        res_manufacturer_list = self.client.get(reverse(
            "taxi:manufacturer-list"))
        self.assertNotEqual(
            res_manufacturer_list.status_code,
            200,
            msg="Driver list accessed")


class PrivateViewTest(TestCase):
    def setUp(self):
        self.user = (get_user_model().objects
                     .create_user(
            username="TestUser",
            password="testPass0rd",
            license_number="ASD15987"
        ))

        manufacturer = Manufacturer.objects.create(
            name="Skoda",
            country="Czechia")
        self.car = Car.objects.create(
            model="Octavia",
            manufacturer=manufacturer)
        self.car.drivers.set([self.user])
        self.urls = [reverse("taxi:car-delete", args=[self.car.pk]),
                     reverse("taxi:driver-update", args=[self.user.pk]),
                     reverse("taxi:manufacturer-create")]

    def test_anonymous_is_redirected(self):  # sprawdza nie zalogowanych
        for url in self.urls:
            with self.subTest(url=url):
                res = self.client.get(url)
                self.assertEqual(res.status_code, 302)
                self.assertTrue(res.url.startswith("/accounts/login/"))

    def test_logged_in_has_access(self):
        self.client.force_login(self.user)
        for url in self.urls:
            with self.subTest(url=url):
                res = self.client.get(url)
                self.assertEqual(res.status_code, 200)


class SearchFieldTest(TestCase):
    def setUp(self):
        self.user = (get_user_model().objects
                     .create_user(
            username="TestUser",
            password="testPass0rd",
            license_number="ASD15987"
        ))
        self.driver_first = (get_user_model().objects
                             .create_user(
            username="doe.doe",
            password="testPass0rd",
            license_number="ASD19287"
        ))
        self.driver_second = (get_user_model().objects
                              .create_user(
            username="dest.doe",
            password="testPass0rd",
            license_number="CSD19287"
        ))
        self.driver_third = (get_user_model().objects
                             .create_user(
            username="dest.moe",
            password="testPass0rd",
            license_number="MSD19697"
        ))

        self.client.force_login(self.user)

    def test_search_first_page(self):
        response = self.client.get(
            reverse("taxi:driver-list"),
            query_params={"username": "est"},
        )
        drivers = list(response.context["driver_list"])
        self.assertIn(self.user, drivers)
        self.assertIn(self.driver_second, drivers)
        self.assertNotIn(self.driver_third, drivers)  # jest na stronie 2
        self.assertNotIn(self.driver_first, drivers)

    def test_search_second_page(self):
        response = self.client.get(
            reverse("taxi:driver-list"),
            query_params={"username": "est", "page": 2},
        )
        drivers = list(response.context["driver_list"])
        self.assertIn(self.driver_third, drivers)
        self.assertNotIn(self.driver_first, drivers)


class SearchCarTest(TestCase):
    def setUp(self):
        self.driver = get_user_model().objects.create_user(
            username="TestUser",
            password="testPass0rd",
            license_number="ASD15987")
        manufacturer = Manufacturer.objects.create(
            name="Suzuki",
            country="Japan")
        self.car = Car.objects.create(
            model="Vitara",
            manufacturer=manufacturer)
        self.car_second = Car.objects.create(
            model="Swift",
            manufacturer=manufacturer)
        self.car.drivers.set([self.driver])
        self.client.force_login(self.driver)

    def test_search_car_result(self):
        respon = self.client.get(
            reverse("taxi:car-list"),
            query_params={"model": "itar"})
        cars_list = list(respon.context["car_list"])
        self.assertIn(self.car, cars_list)
        self.assertNotIn(self.car_second, cars_list)


class SearchManufacturerTest(TestCase):
    def setUp(self):
        self.manufacturer = Manufacturer.objects.create(
            name="Suzuki",
            country="Japan")
        self.manufacturer_sec = Manufacturer.objects.create(
            name="Volkswagen",
            country="Germany")
        self.user = get_user_model().objects.create_user(
            username="TestUser",
            password="testPass0rd",
            license_number="ASD15987")
        self.client.force_login(self.user)

    def test_manufacturer_test(self):
        respon = self.client.get(reverse("taxi:manufacturer-list"),
                                 query_params={"name": "wagen"})
        res_list = list(respon.context["manufacturer_list"])
        self.assertIn(self.manufacturer_sec, res_list)
        self.assertNotIn(self.manufacturer, res_list)
