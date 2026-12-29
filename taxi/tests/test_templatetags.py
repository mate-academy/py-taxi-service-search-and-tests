from django.http import QueryDict
from django.test import RequestFactory, SimpleTestCase

from taxi.templatetags.query_transform import query_transform


class QueryTransformTests(SimpleTestCase):
    def setUp(self):
        self.request = RequestFactory().get("/", {"name": "ford", "page": 2})

    def transform(self, **kwargs):
        result = query_transform({"request": self.request}, **kwargs)
        return QueryDict(result).dict()

    def test_adds_parameter(self):
        self.assertEqual(
            self.transform(sort="asc"),
            {"name": "ford", "page": "2", "sort": "asc"},
        )

    def test_replaces_parameter(self):
        self.assertEqual(
            self.transform(page=3), {"name": "ford", "page": "3"}
        )

    def test_zero_is_kept(self):
        self.assertEqual(self.transform(page=0), {"name": "ford", "page": "0"})

    def test_none_removes_parameter(self):
        self.assertEqual(self.transform(page=None), {"name": "ford"})

    def test_none_ignores_missing_parameter(self):
        self.assertEqual(
            self.transform(sort=None), {"name": "ford", "page": "2"}
        )

    def test_request_is_not_modified(self):
        self.transform(page=3, name=None)

        self.assertEqual(
            self.request.GET.dict(), {"name": "ford", "page": "2"}
        )
