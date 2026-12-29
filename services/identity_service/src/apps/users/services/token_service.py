from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken


class InvalidRefreshToken(Exception):
    """Raised when a refresh token is invalid, expired, or already revoked."""


def logout_user(*, refresh_token: str) -> None:
    """
    Revoke the supplied refresh token.

    The refresh token itself is sufficient to perform logout.
    Access tokens remain valid until their expiration.
    """
    try:
        token = RefreshToken(refresh_token)
        token.blacklist()
    except TokenError as exc:
        raise InvalidRefreshToken from exc
