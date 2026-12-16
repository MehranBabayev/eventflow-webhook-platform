import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework.test import APIClient


User = get_user_model()


@pytest.mark.django_db
def test_registration_success():
    """
    A user can successfully register with valid data.
    """

    client = APIClient()

    payload = {
        "email": "john.smith@example.com",
        "first_name": "John",
        "last_name": "Smith",
        "password": "Violet-River!92-Cloud",
        "password_confirm": "Violet-River!92-Cloud",
    }

    response = client.post(
        reverse("users:register"),
        payload,
        format="json",
    )

    assert response.status_code == 201

    assert response.data["email"] == payload["email"]
    assert response.data["first_name"] == payload["first_name"]
    assert response.data["last_name"] == payload["last_name"]

    assert "id" in response.data
    assert "date_joined" in response.data

    assert "password" not in response.data
    assert "password_confirm" not in response.data

    user = User.objects.get(email=payload["email"])

    assert user.check_password(payload["password"])
    assert user.password != payload["password"]





@pytest.mark.django_db
def test_registration_with_existing_email_returns_400():
    """
    Registration fails when the email address is already registered.
    """

    existing_user = User.objects.create_user(
        email="john.smith@example.com",
        password="Existing-Password!92",
        first_name="John",
        last_name="Smith",
    )

    client = APIClient()

    payload = {
        "email": existing_user.email,
        "first_name": "Another",
        "last_name": "User",
        "password": "Another-Password!92",
        "password_confirm": "Another-Password!92",
    }

    response = client.post(
        reverse("users:register"),
        payload,
        format="json",
    )

    assert response.status_code == 400

    assert "email" in response.data

    assert User.objects.count() == 1