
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
    Creates a user for current-user endpoint tests.
    """
    return User.objects.create_user(
        email="current.user@example.com",
        password="SecurePassword!7391",
        first_name="Current",
        last_name="User",
    )


def test_current_user_with_valid_access_token_returns_user(
    api_client,
    user,
):
    """
    An authenticated user can retrieve their own profile.
    """
    access = AccessToken.for_user(user)

    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access}"
    )

    url = reverse("users:me")
    response = api_client.get(url)

    assert response.status_code == 200

    assert response.data["id"] == str(user.id)
    assert response.data["email"] == user.email
    assert response.data["first_name"] == user.first_name
    assert response.data["last_name"] == user.last_name

    assert set(response.data.keys()) == {
        "id",
        "email",
        "first_name",
        "last_name",
        "date_joined",
    }

    assert "password" not in response.data


def test_current_user_without_token_returns_401(api_client):
    """
    An unauthenticated request cannot access the endpoint.
    """
    url = reverse("users:me")

    response = api_client.get(url)

    assert response.status_code == 401


def test_current_user_with_invalid_token_returns_401(api_client):
    """
    An invalid JWT cannot authenticate the request.
    """
    api_client.credentials(
        HTTP_AUTHORIZATION="Bearer invalid.jwt.token"
    )

    url = reverse("users:me")
    response = api_client.get(url)

    assert response.status_code == 401


def test_current_user_with_refresh_token_returns_401(
    api_client,
    user,
):
    """
    A refresh token cannot be used to access protected resources.
    """
    refresh = RefreshToken.for_user(user)

    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {refresh}"
    )

    url = reverse("users:me")
    response = api_client.get(url)

    assert response.status_code == 401


def test_current_user_with_token_of_inactive_user_returns_401(
    api_client,
    user,
):
    """
    An access token is rejected after its user becomes inactive.
    """
    access = AccessToken.for_user(user)

    user.is_active = False
    user.save(update_fields=["is_active"])

    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access}"
    )

    url = reverse("users:me")
    response = api_client.get(url)

    assert response.status_code == 401
