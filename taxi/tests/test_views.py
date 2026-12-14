from django.urls import reverse

from taxi.tests.base import BaseTest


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
                self.assertRedirects(
                    response,
                    f"{reverse('login')}?next={view}",
                )
