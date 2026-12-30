import jwt
import pytest

from django.urls import reverse
from django.utils import timezone

from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from apps.users.models import User


pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user():
    return User.objects.create_user(
        email="jwt.user@example.com",
        password="SecurePassword!7391",
        first_name="JWT",
        last_name="User",
    )


def test_login_tokens_follow_identity_jwt_contract(api_client, user):
    response = api_client.post(
        reverse("users:login"),
        {
            "email": user.email,
            "password": "SecurePassword!7391",
        },
        format="json",
    )

    assert response.status_code == 200

    access_raw = response.data["access"]
    refresh_raw = response.data["refresh"]

    # Verify the asymmetric signing algorithm in both JWT headers.
    assert jwt.get_unverified_header(access_raw)["alg"] == "RS256"
    assert jwt.get_unverified_header(refresh_raw)["alg"] == "RS256"

    # Constructing these token objects verifies their signatures,
    # issuer and audience using the configured public key.
    access = AccessToken(access_raw)
    refresh = RefreshToken(refresh_raw)

    for token, expected_type in (
        (access, "access"),
        (refresh, "refresh"),
    ):
        assert token["token_type"] == expected_type
        assert token["sub"] == str(user.pk)
        assert token["iss"] == "eventflow-identity"
        assert token["aud"] == "eventflow-webhook"
        assert token["exp"] > int(timezone.now().timestamp())
