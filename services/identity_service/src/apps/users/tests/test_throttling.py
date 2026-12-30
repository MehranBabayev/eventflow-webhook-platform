import pytest

from django.core.cache import cache
from django.test import override_settings
from django.urls import reverse

from rest_framework.test import APIClient


pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture(autouse=True)
def clear_throttle_cache():
    cache.clear()
    yield
    cache.clear()


@override_settings(
    REST_FRAMEWORK={
        "DEFAULT_THROTTLE_RATES": {
            "password_forgot": "5/hour",
            "password_reset": "10/hour",
        },
    }
)
def test_forgot_password_throttles_after_five_requests(api_client):
    url = reverse("users:password_forgot")

    responses = [
        api_client.post(
            url,
            {"email": "missing@example.com"},
            format="json",
        )
        for _ in range(6)
    ]

    assert all(response.status_code == 200 for response in responses[:5])
    assert responses[5].status_code == 429


@override_settings(
    REST_FRAMEWORK={
        "DEFAULT_THROTTLE_RATES": {
            "password_forgot": "5/hour",
            "password_reset": "10/hour",
        },
    }
)
def test_reset_password_throttles_after_ten_requests(api_client):
    url = reverse("users:password_reset")

    payload = {
        "uid": "invalid-uid",
        "token": "invalid-token",
        "new_password": "ResetStrongPassword123!",
        "password_confirm": "ResetStrongPassword123!",
    }

    responses = [
        api_client.post(url, payload, format="json")
        for _ in range(11)
    ]

    assert all(response.status_code == 400 for response in responses[:10])
    assert responses[10].status_code == 429
