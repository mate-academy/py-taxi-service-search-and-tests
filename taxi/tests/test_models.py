from django.contrib.auth import get_user_model

from taxi.tests.base import BaseTest


class ModelTest(BaseTest):
    def test_manufacturer_str(self):
        for i, man in enumerate(self.manufacturer_list):
            with self.subTest(number=i):
                self.assertEqual(str(man), f"{man.name} {man.country}")

    def test_driver_str(self):
        for i, driver in enumerate(self.driver_list):
            with self.subTest(number=i):
                self.assertEqual(
                    str(driver),
                    f"{driver.username}"
                    f" ({driver.first_name} {driver.last_name})",
                )

    def test_car_str(self):
        for i, car in enumerate(self.car_list):
            with self.subTest(number=i):
                self.assertEqual(str(car), car.model)

    def test_create_driver_with_license_number(self):
        username = "test"
        password = "Test_12345"
        license_number = "UTA12345"
        author = get_user_model().objects.create_user(
            username=username,
            password=password,
            license_number=license_number,
        )
        self.assertEqual(author.username, username)
        self.assertEqual(author.license_number, license_number)
        self.assertTrue(author.check_password(password))

    def test_driver_get_absolute_url(self):
        for i, driver in enumerate(self.driver_list):
            with self.subTest(number=i):
                self.assertEqual(
                    driver.get_absolute_url(),
                    f"/drivers/{driver.id}/"
                )
