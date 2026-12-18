import uuid

import pytest

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone


User = get_user_model()

pytestmark = pytest.mark.django_db


def test_user_has_uuid_primary_key():
    """
    Each user receives a unique UUID primary key.
    """
    first_user = User.objects.create_user(
        email="first@example.com",
        password="SecurePassword!7391",
        first_name="First",
        last_name="User",
    )

    second_user = User.objects.create_user(
        email="second@example.com",
        password="SecurePassword!7391",
        first_name="Second",
        last_name="User",
    )

    assert isinstance(first_user.pk, uuid.UUID)
    assert isinstance(second_user.pk, uuid.UUID)
    assert first_user.pk != second_user.pk


def test_user_authentication_configuration():
    """
    Email is the authentication identifier.
    First and last names are required by createsuperuser.
    """
    assert User.USERNAME_FIELD == "email"
    assert User.REQUIRED_FIELDS == ["first_name", "last_name"]


def test_user_string_representation():
    """
    The string representation of a user is their email address.
    """
    user = User.objects.create_user(
        email="model.user@example.com",
        password="SecurePassword!7391",
        first_name="Model",
        last_name="User",
    )

    assert str(user) == "model.user@example.com"


def test_user_name_methods():
    """
    Full name and short name return the expected values.
    """
    user = User.objects.create_user(
        email="model.names@example.com",
        password="SecurePassword!7391",
        first_name="John",
        last_name="Smith",
    )

    assert user.get_full_name() == "John Smith"
    assert user.get_short_name() == "John"


def test_user_default_values_and_date_joined():
    """
    Default account flags and automatic join date are populated.
    """
    user = User.objects.create_user(
        email="model.defaults@example.com",
        password="SecurePassword!7391",
        first_name="Default",
        last_name="User",
    )

    assert user.is_active is True
    assert user.is_staff is False

    assert user.date_joined is not None
    assert timezone.is_aware(user.date_joined)


def test_database_prevents_case_insensitive_duplicate_emails():
    """
    The database rejects email duplicates regardless of letter case.

    This bypasses UserManager intentionally, so the test verifies
    the database constraint rather than application-level validation.
    """
    User.objects.create_user(
        email="case@example.com",
        password="SecurePassword!7391",
        first_name="First",
        last_name="User",
    )

    duplicate_user = User(
        email="CASE@example.com",
        password="!",
        first_name="Second",
        last_name="User",
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            duplicate_user.save(force_insert=True)
