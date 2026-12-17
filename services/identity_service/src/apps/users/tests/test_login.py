
import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework.test import APIClient


User = get_user_model()

pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    """
    Provides an APIClient instance for making HTTP requests.
    """
    return APIClient()


@pytest.fixture
def user():
    """
    Creates a user for authentication tests.
    """
    return User.objects.create_user(
        email="login.user@example.com",
        password="SecurePassword!7391",
        first_name="Login",
        last_name="User",
    )


def test_login_success(api_client, user):
    """
    An active user can obtain an access and refresh token.
    """
    url = reverse("users:login")

    response = api_client.post(
        url,
        {
            "email": user.email,
            "password": "SecurePassword!7391",
        },
        format="json",
    )

    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data
    assert response.data["access"]
    assert response.data["refresh"]
    assert "password" not in response.data


def test_login_with_incorrect_password_returns_401(api_client, user):
    """
    Authentication fails when the password is incorrect.
    """
    url = reverse("users:login")

    response = api_client.post(
        url,
        {
            "email": user.email,
            "password": "WrongPassword!7391",
        },
        format="json",
    )

    assert response.status_code == 401
    assert "access" not in response.data
    assert "refresh" not in response.data


def test_login_with_unknown_email_returns_401(api_client):
    """
    Authentication fails when the email does not belong to any user.
    """
    url = reverse("users:login")

    response = api_client.post(
        url,
        {
            "email": "unknown.user@example.com",
            "password": "SecurePassword!7391",
        },
        format="json",
    )

    assert response.status_code == 401
    assert "access" not in response.data
    assert "refresh" not in response.data


def test_login_with_inactive_user_returns_401(api_client, user):
    """
    An inactive user cannot obtain tokens.
    """
    user.is_active = False
    user.save(update_fields=["is_active"])

    url = reverse("users:login")

    response = api_client.post(
        url,
        {
            "email": user.email,
            "password": "SecurePassword!7391",
        },
        format="json",
    )

    assert response.status_code == 401
    assert "access" not in response.data
    assert "refresh" not in response.data


@pytest.mark.parametrize(
    "payload",
    [
        {"password": "SecurePassword!7391"},
        {"email": "login.user@example.com"},
    ],
    ids=["missing-email", "missing-password"],
)
def test_login_with_missing_credentials_returns_400(api_client, payload):
    """
    Both email and password are required for login.
    """
    url = reverse("users:login")

    response = api_client.post(
        url,
        payload,
        format="json",
    )

    assert response.status_code == 400
    assert "access" not in response.data
    assert "refresh" not in response.data
