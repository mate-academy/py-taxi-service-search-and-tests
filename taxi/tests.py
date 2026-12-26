from django.contrib.auth import get_user_model
from django.test import TestCase

class ListViewTest(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create(
            username="testuser",
            email="testuser@test.com",
            password="1234567890"
        )
        self.client.force_login(self.user)

    def tearDown(self) -> None:
        pass

    def test_car_get_queryset(self):
        req = self.client.get("/cars/", {"subpage": "Toyota"})
        print(f"Hey! {req.content.decode("utf-8")}")

    def test_driver_get_queryset(self):
        pass

    def test_manufacturer_get_queryset(self):
        pass