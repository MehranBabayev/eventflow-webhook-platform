import pytest

from django.core import mail
from django.test import override_settings
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from rest_framework.test import APIClient

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
)

from apps.users.models import User
from django.contrib.auth.tokens import default_token_generator


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="test@example.com",
        password="StrongPassword123!",
        first_name="Test",
        last_name="User",
    )


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_authenticated_user_can_change_password(user, api_client):
    api_client.force_authenticate(user=user)

    response = api_client.post(
        reverse("users:password_change"),
        {
            "current_password": "StrongPassword123!",
            "new_password": "AnotherStrongPassword123!",
            "password_confirm": "AnotherStrongPassword123!",
        },
        format="json",
    )

    user.refresh_from_db()

    assert response.status_code == 200
    assert user.check_password("AnotherStrongPassword123!")
    assert not user.check_password("StrongPassword123!")


@pytest.mark.django_db
def test_change_password_revokes_refresh_tokens(user, api_client):
    refresh = RefreshToken.for_user(user)
    token_jti = refresh["jti"]

    api_client.force_authenticate(user=user)

    response = api_client.post(
        reverse("users:password_change"),
        {
            "current_password": "StrongPassword123!",
            "new_password": "AnotherStrongPassword123!",
            "password_confirm": "AnotherStrongPassword123!",
        },
        format="json",
    )

    assert response.status_code == 200

    assert BlacklistedToken.objects.filter(
        token__jti=token_jti
    ).exists()


@pytest.mark.django_db
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"
)
def test_forgot_password_has_generic_response(user, api_client):
    existing_response = api_client.post(
        reverse("users:password_forgot"),
        {"email": user.email},
        format="json",
    )

    missing_response = api_client.post(
        reverse("users:password_forgot"),
        {"email": "missing@example.com"},
        format="json",
    )

    assert existing_response.status_code == 200
    assert missing_response.status_code == 200
    assert existing_response.data == missing_response.data

    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == [user.email]


@pytest.mark.django_db
def test_user_can_reset_password_with_valid_token(user, api_client):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    response = api_client.post(
        reverse("users:password_reset"),
        {
            "uid": uid,
            "token": token,
            "new_password": "ResetStrongPassword123!",
            "password_confirm": "ResetStrongPassword123!",
        },
        format="json",
    )

    user.refresh_from_db()

    assert response.status_code == 200
    assert user.check_password("ResetStrongPassword123!")


@pytest.mark.django_db
def test_reset_password_rejects_invalid_token(user, api_client):
    uid = urlsafe_base64_encode(force_bytes(user.pk))

    response = api_client.post(
        reverse("users:password_reset"),
        {
            "uid": uid,
            "token": "invalid-token",
            "new_password": "ResetStrongPassword123!",
            "password_confirm": "ResetStrongPassword123!",
        },
        format="json",
    )

    user.refresh_from_db()

    assert response.status_code == 400
    assert user.check_password("StrongPassword123!")