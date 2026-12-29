from dataclasses import dataclass
from uuid import UUID

import jwt
from django.conf import settings
from rest_framework.authentication import (
    BaseAuthentication,
    get_authorization_header,
)
from rest_framework.exceptions import AuthenticationFailed


@dataclass(frozen=True, slots=True)
class AuthenticatedIdentity:
    """
    Lightweight representation of an authenticated Identity user.

    Webhook validates Identity JWTs locally and does not query
    the Identity database.
    """

    id: UUID

    @property
    def pk(self) -> UUID:
        return self.id

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    def __str__(self) -> str:
        return str(self.id)


class IdentityJWTAuthentication(BaseAuthentication):
    """
    Authenticate requests using RS256 Access Tokens issued by Identity.
    """

    keyword = b"bearer"

    def authenticate(self, request):
        parts = get_authorization_header(request).split()

        if not parts:
            return None

        if parts[0].lower() != self.keyword:
            return None

        if len(parts) != 2:
            raise AuthenticationFailed("Invalid Authorization header.")

        try:
            raw_token = parts[1].decode("ascii")

            payload = jwt.decode(
                raw_token,
                settings.WEBHOOK_JWT_PUBLIC_KEY,
                algorithms=[settings.WEBHOOK_JWT_ALGORITHM],
                issuer=settings.WEBHOOK_JWT_ISSUER,
                audience=settings.WEBHOOK_JWT_AUDIENCE,
                options={
                    "require": [
                        "exp",
                        "iss",
                        "aud",
                        "sub",
                        "token_type",
                    ],
                },
            )
        except (UnicodeDecodeError, jwt.PyJWTError) as exc:
            raise AuthenticationFailed(
                "Invalid or expired access token."
            ) from exc

        if payload.get("token_type") != "access":
            raise AuthenticationFailed("Access token required.")

        subject = payload.get("sub")

        if not isinstance(subject, str):
            raise AuthenticationFailed("Invalid token subject.")

        try:
            user_id = UUID(subject)
        except ValueError as exc:
            raise AuthenticationFailed(
                "Invalid token subject."
            ) from exc

        if str(user_id) != subject:
            raise AuthenticationFailed("Invalid token subject.")

        return AuthenticatedIdentity(id=user_id), payload

    def authenticate_header(self, request) -> str:
        return "Bearer"
