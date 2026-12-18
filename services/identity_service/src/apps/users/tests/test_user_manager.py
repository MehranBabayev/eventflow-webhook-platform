import pytest

from django.contrib.auth import get_user_model


User = get_user_model()

pytestmark = pytest.mark.django_db


def test_create_user_success():
    """
    A user is created with the expected fields and default flags.
    """
    user = User.objects.create_user(
        email="manager.user@example.com",
        password="SecurePassword!7391",
        first_name="Mehran",
        last_name="Babayev",
    )

    assert user.pk is not None
    assert user.email == "manager.user@example.com"
    assert user.first_name == "Mehran"
    assert user.last_name == "Babayev"

    assert user.is_active is True
    assert user.is_staff is False
    assert user.is_superuser is False

    assert User.objects.filter(pk=user.pk).exists()


def test_create_user_normalizes_email_and_names():
    """
    Email and names are stripped and email is lowercased.
    """
    user = User.objects.create_user(
        email="  Mehran.Babayev@GMAIL.COM  ",
        password="SecurePassword!7391",
        first_name="  Mehran  ",
        last_name="  Babayev  ",
    )

    assert user.email == "mehran.babayev@gmail.com"
    assert user.first_name == "Mehran"
    assert user.last_name == "Babayev"


def test_create_user_hashes_password():
    """
    The raw password is never stored in the database.
    """
    raw_password = "SecurePassword!7391"

    user = User.objects.create_user(
        email="password.user@example.com",
        password=raw_password,
        first_name="Password",
        last_name="User",
    )

    assert user.password != raw_password
    assert user.check_password(raw_password) is True
    assert user.check_password("WrongPassword!7391") is False


def test_create_user_without_email_raises_value_error():
    """
    Creating a user without an email address is forbidden.
    """
    with pytest.raises(
        ValueError,
        match="The email address must be provided.",
    ):
        User.objects.create_user(
            email=None,
            password="SecurePassword!7391",
            first_name="Test",
            last_name="User",
        )

    assert User.objects.count() == 0


def test_create_user_without_password_raises_value_error():
    """
    Creating a user without a password is forbidden.
    """
    with pytest.raises(
        ValueError,
        match="A password must be provided.",
    ):
        User.objects.create_user(
            email="password.missing@example.com",
            password=None,
            first_name="Test",
            last_name="User",
        )

    assert User.objects.count() == 0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("first_name", None),
        ("last_name", None),
    ],
)
def test_create_user_without_required_name_raises_value_error(field, value):
    """
    Creating a user without a required name is forbidden.
    """
    user_data = {
        "email": "missing.name@example.com",
        "password": "SecurePassword!7391",
        "first_name": "Test",
        "last_name": "User",
    }
    user_data[field] = value

    with pytest.raises(ValueError):
        User.objects.create_user(**user_data)

    assert User.objects.count() == 0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("first_name", "   "),
        ("last_name", "   "),
    ],
)
def test_create_user_with_blank_name_raises_value_error(field, value):
    """
    Names containing only whitespace are rejected.
    """
    user_data = {
        "email": "blank.name@example.com",
        "password": "SecurePassword!7391",
        "first_name": "Test",
        "last_name": "User",
    }
    user_data[field] = value

    with pytest.raises(ValueError):
        User.objects.create_user(**user_data)

    assert User.objects.count() == 0


def test_create_user_with_empty_password_raises_value_error():
    """
    An empty password is rejected.
    """
    with pytest.raises(
        ValueError,
        match="A password must be provided.",
    ):
        User.objects.create_user(
            email="empty.password@example.com",
            password="",
            first_name="Test",
            last_name="User",
        )

    assert User.objects.count() == 0


def test_create_superuser_success():
    """
    A superuser is created with all required administrative flags.
    """
    user = User.objects.create_superuser(
        email="admin@example.com",
        password="SecurePassword!7391",
        first_name="Admin",
        last_name="User",
    )

    assert user.email == "admin@example.com"
    assert user.is_staff is True
    assert user.is_superuser is True
    assert user.is_active is True

    assert user.check_password("SecurePassword!7391")
    assert User.objects.filter(pk=user.pk).exists()


@pytest.mark.parametrize(
    ("flag", "value", "expected_message"),
    [
        (
            "is_staff",
            False,
            "Superuser must have is_staff=True.",
        ),
        (
            "is_superuser",
            False,
            "Superuser must have is_superuser=True.",
        ),
        (
            "is_active",
            False,
            "Superuser must have is_active=True.",
        ),
    ],
)
def test_create_superuser_with_invalid_flag_raises_value_error(
    flag,
    value,
    expected_message,
):
    """
    A superuser cannot be created with an invalid administrative flag.
    """
    extra_fields = {
        "first_name": "Admin",
        "last_name": "User",
        flag: value,
    }

    with pytest.raises(ValueError, match=expected_message):
        User.objects.create_superuser(
            email="invalid.admin@example.com",
            password="SecurePassword!7391",
            **extra_fields,
        )

    assert User.objects.count() == 0
