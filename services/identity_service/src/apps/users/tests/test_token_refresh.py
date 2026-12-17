
import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken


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
    Creates a user for token refresh tests.
    """
    return User.objects.create_user(
        email="refresh.user@example.com",
        password="SecurePassword!7391",
        first_name="Refresh",
        last_name="User",
    )


def test_token_refresh_success(api_client, user):
    """
    A valid refresh token returns a new access token.
    """
    refresh = RefreshToken.for_user(user)

    url = reverse("users:token_refresh")

    response = api_client.post(
        url,
        {"refresh": str(refresh)},
        format="json",
    )

    assert response.status_code == 200
    assert "access" in response.data
    assert response.data["access"]

    # Refresh token rotation is currently disabled.
    assert "refresh" not in response.data


def test_token_refresh_with_invalid_token_returns_401(api_client):
    """
    An invalid refresh token is rejected.
    """
    url = reverse("users:token_refresh")

    response = api_client.post(
        url,
        {"refresh": "invalid.refresh.token"},
        format="json",
    )

    assert response.status_code == 401
    assert "access" not in response.data


def test_token_refresh_without_token_returns_400(api_client):
    """
    The refresh field is required.
    """
    url = reverse("users:token_refresh")

    response = api_client.post(
        url,
        {},
        format="json",
    )

    assert response.status_code == 400
    assert "refresh" in response.data


def test_token_refresh_with_access_token_returns_401(api_client, user):
    """
    An access token cannot be used as a refresh token.
    """
    access = AccessToken.for_user(user)

    url = reverse("users:token_refresh")

    response = api_client.post(
        url,
        {"refresh": str(access)},
        format="json",
    )

    assert response.status_code == 401
    assert "access" not in response.data


def test_token_refresh_with_malformed_token_returns_401(api_client):
    """
    A malformed token is rejected.
    """
    url = reverse("users:token_refresh")

    response = api_client.post(
        url,
        {"refresh": "this-is-not-a-jwt"},
        format="json",
    )

    assert response.status_code == 401
    assert "access" not in response.data
