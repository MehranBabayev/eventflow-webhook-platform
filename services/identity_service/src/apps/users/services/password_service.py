import binascii
import logging
from smtplib import SMTPException
from urllib.parse import urlencode, urlsplit, urlunsplit
from uuid import UUID

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)


logger = logging.getLogger(__name__)
User = get_user_model()


class InvalidCurrentPassword(Exception):
    """Raised when the supplied current password is incorrect."""


class SamePasswordError(Exception):
    """Raised when the new password equals the current password."""


class InvalidPasswordResetToken(Exception):
    """Raised when a password reset link is invalid or expired."""


def revoke_user_refresh_tokens(user) -> None:
    """
    Blacklist all outstanding refresh tokens belonging to the user.

    Access tokens are not revoked by this operation. They remain valid
    until their expiration unless an additional access-token revocation
    mechanism is implemented.
    """
    already_blacklisted_ids = BlacklistedToken.objects.filter(
        token__user=user,
    ).values_list("token_id", flat=True)

    outstanding_token_ids = (
        OutstandingToken.objects.filter(user=user)
        .exclude(pk__in=already_blacklisted_ids)
        .values_list("pk", flat=True)
    )

    BlacklistedToken.objects.bulk_create(
        [
            BlacklistedToken(token_id=token_id)
            for token_id in outstanding_token_ids
        ],
        ignore_conflicts=True,
    )


def change_user_password(
    *,
    user,
    current_password: str,
    new_password: str,
):
    """
    Change the authenticated user's password.

    Locking the user row prevents concurrent password changes from
    validating against a stale password value.
    """
    if new_password is None or not str(new_password).strip():
        raise DjangoValidationError({
            "new_password": "Password cannot be empty or contain only whitespace.",
        })

    with transaction.atomic():
        locked_user = User.objects.select_for_update().get(pk=user.pk)

        if not locked_user.check_password(current_password):
            raise InvalidCurrentPassword

        if locked_user.check_password(new_password):
            raise SamePasswordError

        validate_password(new_password, user=locked_user)

        locked_user.set_password(new_password)
        locked_user.save(update_fields=["password"])

        revoke_user_refresh_tokens(locked_user)

        return locked_user


def request_password_reset(email: str) -> None:
    """
    Send a password reset email when an active account exists.

    The caller always returns the same public API response, regardless
    of whether the account exists.
    """
    email = email.strip().lower()

    user = User.objects.filter(
        email__iexact=email,
        is_active=True,
    ).first()

    if user is None:
        return

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    reset_url = _build_password_reset_url(uid=uid, token=token)

    message = (
        "We received a request to reset your EventFlow password.\n\n"
        f"Reset your password: {reset_url}\n\n"
        "If you did not request this change, you can ignore this email."
    )

    try:
        send_mail(
            subject="Reset your EventFlow password",
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
    except (SMTPException, OSError) as exp:
        # Expected mail infrastructure failures must not reveal account existence.
        logger.exception("Failed to send a password reset email: %s", exp)


def reset_user_password(
    *,
    uidb64: str,
    token: str,
    new_password: str,
):
    """
    Validate a password reset link and set the new password.

    The token is checked after locking the user row. This prevents two
    concurrent reset requests from both using the same valid token.
    """
    if new_password is None or not str(new_password).strip():
        raise DjangoValidationError({
            "new_password": "Password cannot be empty or contain only whitespace.",
        })

    try:
        decoded_uid = urlsafe_base64_decode(uidb64).decode("utf-8")
        user_id = UUID(decoded_uid)
    except (
        TypeError,
        ValueError,
        UnicodeDecodeError,
        binascii.Error,
    ) as exp:
        raise InvalidPasswordResetToken from exp

    try:
        with transaction.atomic():
            locked_user = (
                User.objects.select_for_update()
                .get(pk=user_id, is_active=True)
            )

            if not default_token_generator.check_token(locked_user, token):
                raise InvalidPasswordResetToken

            if locked_user.check_password(new_password):
                raise SamePasswordError

            validate_password(new_password, user=locked_user)

            locked_user.set_password(new_password)
            locked_user.save(update_fields=["password"])

            revoke_user_refresh_tokens(locked_user)

            return locked_user

    except User.DoesNotExist as exp:
        raise InvalidPasswordResetToken from exp


def _build_password_reset_url(*, uid: str, token: str) -> str:
    """
    Add UID and token to the configured frontend reset URL.
    """
    base_url = settings.PASSWORD_RESET_URL
    parts = urlsplit(base_url)
    query = parts.query

    reset_parameters = urlencode({
        "uid": uid,
        "token": token,
    })

    combined_query = f"{query}&{reset_parameters}" if query else reset_parameters

    return urlunsplit((
        parts.scheme,
        parts.netloc,
        parts.path,
        combined_query,
        parts.fragment,
    ))