from django.test import TestCase

from taxi.forms import ManufacturerSearchForm, DriverSearchForm, CarSearchForm


class ManufacturerSearchNameLengthTest(TestCase):
    def test_manufacturer_name_length_up_to_255_chars_and_no_longer(self):
        correct_form = ManufacturerSearchForm(data={"name": "BYD"})
        too_long_form = ManufacturerSearchForm(data={"name": "a" * 256})
        max_form = ManufacturerSearchForm(data={"name": "a" * 255})

        self.assertTrue(correct_form.is_valid())
        self.assertTrue(max_form.is_valid())
        self.assertFalse(too_long_form.is_valid())

    def test_manufacturer_empty_name_is_valid(self):
        form = ManufacturerSearchForm(data={"name": ""})
        self.assertTrue(form.is_valid())


class DriverSearchNameLengthTest(TestCase):
    def test_driver_username_length_up_to_255_chars_and_no_longer(self):
        correct_form = DriverSearchForm(data={"username": "john"})
        too_long_form = DriverSearchForm(data={"username": "a" * 256})
        max_form = DriverSearchForm(data={"username": "a" * 255})

        self.assertTrue(correct_form.is_valid())
        self.assertTrue(max_form.is_valid())
        self.assertFalse(too_long_form.is_valid())

    def test_driver_empty_username_is_valid(self):
        form = DriverSearchForm(data={"username": ""})
        self.assertTrue(form.is_valid())


class CarSearchNameLengthTest(TestCase):
    def test_car_model_length_up_to_255_chars_and_no_longer(self):
        correct_form = CarSearchForm(data={"model": "civic"})
        too_long_form = CarSearchForm(data={"model": "a" * 256})
        max_form = CarSearchForm(data={"model": "a" * 255})

        self.assertTrue(correct_form.is_valid())
        self.assertTrue(max_form.is_valid())
        self.assertFalse(too_long_form.is_valid())

    def test_car_empty_name_is_valid(self):
        form = CarSearchForm(data={"model": ""})
        self.assertTrue(form.is_valid())
