from django.urls import reverse

from taxi.tests.base import BaseTest

CAR_LIST_URL = reverse("taxi:car-list")
MANUFACTURER_LIST_URL = reverse("taxi:manufacturer-list")
DRIVER_LIST_URL = reverse("taxi:driver-list")


class SearchViewTest(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.driver_list[0])

    def test_search_car(self):
        for i, car in enumerate(self.car_list):
            with self.subTest(i=i):
                response = self.client.get(CAR_LIST_URL, {"model": car.model})
                self.assertEqual(response.status_code, 200)
                self.assertQuerySetEqual(
                    response.context["car_list"],
                    [self.car_list[i]],
                    ordered=False,
                )

    def test_search_manufacturer(self):
        for i, man in enumerate(self.manufacturer_list):
            with self.subTest(i=i):
                response = self.client.get(
                    MANUFACTURER_LIST_URL,
                    {"name": man.name}
                )
                self.assertEqual(response.status_code, 200)
                self.assertQuerySetEqual(
                    response.context["manufacturer_list"],
                    [self.manufacturer_list[i]],
                    ordered=False,
                )

    def test_search_driver(self):
        for i, driver in enumerate(self.driver_list):
            with self.subTest(i=i):
                response = self.client.get(
                    DRIVER_LIST_URL, {"username": driver.username}
                )
                self.assertEqual(response.status_code, 200)
                self.assertQuerySetEqual(
                    response.context["driver_list"],
                    [self.driver_list[i]],
                    ordered=False,
                )


class PublicTest(BaseTest):
    def test_login_required(self):
        views_to_check = [
            reverse("taxi:manufacturer-list"),
            reverse("taxi:manufacturer-create"),
            reverse("taxi:manufacturer-update", kwargs={"pk": 1}),
            reverse("taxi:manufacturer-delete", kwargs={"pk": 1}),
            reverse("taxi:car-list"),
            reverse("taxi:car-create"),
            reverse("taxi:car-update", kwargs={"pk": 1}),
            reverse("taxi:car-delete", kwargs={"pk": 1}),
            reverse("taxi:driver-list"),
            reverse("taxi:driver-create"),
            reverse("taxi:driver-update", kwargs={"pk": 1}),
            reverse("taxi:driver-delete", kwargs={"pk": 1}),
            reverse("taxi:index"),
        ]

        for i, view in enumerate(views_to_check):
            with self.subTest(i=i):
                response = self.client.get(view)
                self.assertNotEqual(response.status_code, 200)
