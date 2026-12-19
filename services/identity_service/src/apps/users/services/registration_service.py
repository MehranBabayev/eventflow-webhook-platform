from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction


User = get_user_model()


class EmailAlreadyExists(Exception):
    """Raised when a user with the given email already exists."""


def register_user(
    *,
    email: str,
    password: str,
    first_name: str,
    last_name: str,
):
    """
    Validate registration policy and create a new user.

    Database constraints remain the final authority for email uniqueness.
    """
    email = email.strip().lower()
    first_name = first_name.strip()
    last_name = last_name.strip()

    if not email:
        raise DjangoValidationError({"email": "Email is required."})

    if not first_name:
        raise DjangoValidationError({"first_name": "First name is required."})

    if not last_name:
        raise DjangoValidationError({"last_name": "Last name is required."})

    if password is None or not str(password).strip():
        raise DjangoValidationError({
            "password": "Password cannot be empty or contain only whitespace.",
        })

    user = User(
        email=email,
        first_name=first_name,
        last_name=last_name,
    )
    validate_password(password, user=user)

    try:
        with transaction.atomic():
            return User.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
            )
    except IntegrityError as exp:
        cause = exp.__cause__
        diagnostics = getattr(cause, "diag", None)
        constraint_name = getattr(diagnostics, "constraint_name", None)

        email_constraints = {
            "users_user_email_key",
            "users_user_email_ci_uniqueness",
        }

        if constraint_name in email_constraints:
            raise EmailAlreadyExists from exp

        raise