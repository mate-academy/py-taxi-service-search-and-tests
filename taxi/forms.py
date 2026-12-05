from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from taxi.models import Car, Driver

LICENSE_LENGTH = 8


def validate_license_number(license_number: str) -> str:
    if len(license_number) != LICENSE_LENGTH:
        raise ValidationError(
            f"License number should consist of {LICENSE_LENGTH} characters"
        )

    letters, digits = license_number[:3], license_number[3:]

    if not (letters.isascii() and letters.isalpha() and letters.isupper()):
        raise ValidationError(
            "First 3 characters should be uppercase letters"
        )

    if not digits.isdigit():
        raise ValidationError("Last 5 characters should be digits")

    return license_number


class CarForm(forms.ModelForm):
    drivers = forms.ModelMultipleChoiceField(
        queryset=get_user_model().objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    class Meta:
        model = Car
        fields = "__all__"


class DriverCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Driver
        fields = UserCreationForm.Meta.fields + (
            "license_number",
            "first_name",
            "last_name",
        )

    def clean_license_number(self) -> str:
        return validate_license_number(self.cleaned_data["license_number"])


class DriverLicenseUpdateForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = ["license_number"]

    def clean_license_number(self) -> str:
        return validate_license_number(self.cleaned_data["license_number"])


def search_field(placeholder: str) -> forms.CharField:
    return forms.CharField(
        max_length=255,
        required=False,
        label="",
        widget=forms.TextInput(
            attrs={"placeholder": placeholder, "class": "form-control"}
        ),
    )


class DriverSearchForm(forms.Form):
    username = search_field("Search by username")


class CarSearchForm(forms.Form):
    model = search_field("Search by model")


class ManufacturerSearchForm(forms.Form):
    name = search_field("Search by name")
