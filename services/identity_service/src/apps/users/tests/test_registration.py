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






@pytest.mark.django_db
def test_registration_with_password_mismatch_returns_400():
    """
    Registration fails when password and password_confirm do not match.
    """

    client = APIClient()

    payload = {
        "email": "john.smith@example.com",
        "first_name": "John",
        "last_name": "Smith",
        "password": "Violet-River!92-Cloud",
        "password_confirm": "Different-Password!92",
    }

    response = client.post(
        reverse("users:register"),
        payload,
        format="json",
    )

    assert response.status_code == 400
    assert "password_confirm" in response.data
    assert User.objects.count() == 0







@pytest.mark.django_db
def test_registration_with_weak_password_returns_400():
    """
    Registration fails when the password does not satisfy Django's
    password validation rules.
    """

    client = APIClient()

    payload = {
        "email": "john.smith@example.com",
        "first_name": "John",
        "last_name": "Smith",
        "password": "12345678",
        "password_confirm": "12345678",
    }

    response = client.post(
        reverse("users:register"),
        payload,
        format="json",
    )

    assert response.status_code == 400
    assert "password" in response.data
    assert User.objects.count() == 0








@pytest.mark.django_db
def test_registration_with_invalid_email_returns_400():
    """
    Registration fails when the email address is invalid.
    """

    client = APIClient()

    payload = {
        "email": "not-an-email",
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

    assert response.status_code == 400
    assert "email" in response.data
    assert User.objects.count() == 0






@pytest.mark.django_db
def test_registration_with_case_insensitive_duplicate_email_returns_400():
    """
    Registration fails when the email already exists
    with a different letter case.
    """

    User.objects.create_user(
        email="john.smith@example.com",
        password="Existing-Password!92",
        first_name="John",
        last_name="Smith",
    )

    client = APIClient()

    payload = {
        "email": "JOHN.SMITH@EXAMPLE.COM",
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








@pytest.mark.django_db
def test_registration_normalizes_email_to_lowercase():
    """
    Email address is normalized to lowercase during registration.
    """

    client = APIClient()

    payload = {
        "email": "JOHN.SMITH@EXAMPLE.COM",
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

    expected_email = "john.smith@example.com"

    assert response.data["email"] == expected_email

    user = User.objects.get(email=expected_email)

    assert user.email == expected_email
    assert User.objects.count() == 1








@pytest.mark.django_db
@pytest.mark.parametrize(
    "missing_field",
    [
        "email",
        "first_name",
        "last_name",
        "password",
        "password_confirm",
    ],
)
def test_registration_with_missing_required_field_returns_400(missing_field):
    """
    Registration fails when any required field is missing.
    """

    client = APIClient()

    payload = {
        "email": "john.smith@example.com",
        "first_name": "John",
        "last_name": "Smith",
        "password": "Violet-River!92-Cloud",
        "password_confirm": "Violet-River!92-Cloud",
    }

    payload.pop(missing_field)

    response = client.post(
        reverse("users:register"),
        payload,
        format="json",
    )

    assert response.status_code == 400
    assert missing_field in response.data
    assert User.objects.count() == 0




@pytest.mark.django_db
@pytest.mark.parametrize(
    "field",
    ["first_name", "last_name"],
)
def test_registration_with_blank_name_returns_400(field):
    """
    Registration fails when first_name or last_name is blank.
    """

    client = APIClient()

    payload = {
        "email": "john.smith@example.com",
        "first_name": "John",
        "last_name": "Smith",
        "password": "Violet-River!92-Cloud",
        "password_confirm": "Violet-River!92-Cloud",
    }

    payload[field] = ""

    response = client.post(
        reverse("users:register"),
        payload,
        format="json",
    )

    assert response.status_code == 400
    assert field in response.data
    assert User.objects.count() == 0






@pytest.mark.django_db
@pytest.mark.parametrize(
    "field",
    ["first_name", "last_name"],
)
def test_registration_with_name_exceeding_max_length_returns_400(field):
    """
    Registration fails when a name exceeds 150 characters.
    """

    client = APIClient()

    payload = {
        "email": "john.smith@example.com",
        "first_name": "John",
        "last_name": "Smith",
        "password": "Violet-River!92-Cloud",
        "password_confirm": "Violet-River!92-Cloud",
    }

    payload[field] = "A" * 151

    response = client.post(
        reverse("users:register"),
        payload,
        format="json",
    )

    assert response.status_code == 400
    assert field in response.data
    assert User.objects.count() == 0







@pytest.mark.django_db
@pytest.mark.parametrize(
    "field",
    ["first_name", "last_name"],
)
def test_registration_with_name_at_max_length_succeeds(field):
    """
    Registration succeeds when a name contains exactly 150 characters.
    """

    client = APIClient()

    payload = {
        "email": "john.smith@example.com",
        "first_name": "John",
        "last_name": "Smith",
        "password": "Violet-River!92-Cloud",
        "password_confirm": "Violet-River!92-Cloud",
    }

    payload[field] = "A" * 150

    response = client.post(
        reverse("users:register"),
        payload,
        format="json",
    )

    assert response.status_code == 201
    assert len(response.data[field]) == 150

    user = User.objects.get(email="john.smith@example.com")

    assert len(getattr(user, field)) == 150
    assert User.objects.count() == 1






@pytest.mark.django_db
@pytest.mark.parametrize(
    "field",
    ["first_name", "last_name"],
)
def test_registration_with_whitespace_only_name_returns_400(field):
    """
    Registration fails when a name contains only whitespace.
    """

    client = APIClient()

    payload = {
        "email": "john.smith@example.com",
        "first_name": "John",
        "last_name": "Smith",
        "password": "Violet-River!92-Cloud",
        "password_confirm": "Violet-River!92-Cloud",
    }

    payload[field] = "   "

    response = client.post(
        reverse("users:register"),
        payload,
        format="json",
    )

    assert response.status_code == 400
    assert field in response.data
    assert User.objects.count() == 0
