import pytest

from django.urls import reverse

from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken

from apps.users.models import User


pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user():
    return User.objects.create_user(
        email="logout.user@example.com",
        password="SecurePassword!7391",
        first_name="Logout",
        last_name="User",
    )


def test_logout_revokes_only_the_supplied_refresh_token(user, api_client):
    first_refresh = RefreshToken.for_user(user)
    second_refresh = RefreshToken.for_user(user)

    first_jti = first_refresh["jti"]
    second_jti = second_refresh["jti"]

    response = api_client.post(
        reverse("users:logout"),
        {"refresh": str(first_refresh)},
        format="json",
    )

    assert response.status_code == 200

    assert BlacklistedToken.objects.filter(
        token__jti=first_jti,
    ).exists()

    assert not BlacklistedToken.objects.filter(
        token__jti=second_jti,
    ).exists()


def test_logout_rejects_already_revoked_refresh_token(user, api_client):
    refresh = RefreshToken.for_user(user)
    payload = {"refresh": str(refresh)}

    first_response = api_client.post(
        reverse("users:logout"),
        payload,
        format="json",
    )

    second_response = api_client.post(
        reverse("users:logout"),
        payload,
        format="json",
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"refresh": "invalid.refresh.token"},
    ],
    ids=["missing-refresh", "invalid-refresh"],
)
def test_logout_rejects_missing_or_invalid_refresh_token(
    api_client,
    payload,
):
    response = api_client.post(
        reverse("users:logout"),
        payload,
        format="json",
    )

    assert response.status_code == 400
