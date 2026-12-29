# Identity → Webhook JWT Integration Contract

## 1. Responsibility

Identity Service is responsible for:
- User registration and credential management.
- Authentication of user credentials.
- Issuing Access and Refresh Tokens.
- Refresh token revocation.

Webhook Service is responsible for:
- Authenticating incoming API requests.
- Validating Identity Access Tokens locally.
- Identifying the authenticated user through the JWT subject.

Webhook does not issue tokens and does not access the Identity database
during request authentication.

## 2. Token contract

Webhook accepts Identity Access Tokens with the following properties:

| Property | Required value |
|---|---|
| Signing algorithm | RS256 |
| Issuer (`iss`) | `eventflow-identity` |
| Audience (`aud`) | `eventflow-webhook` |
| Subject (`sub`) | Canonical UUID string |
| Token type (`token_type`) | `access` |
| Expiration (`exp`) | Required and validated |

Refresh Tokens must never be accepted as API credentials.

## 3. Signature verification

Identity signs tokens using its RSA private key.

Webhook verifies signatures using a trusted copy of the Identity public key.

The private key must never be copied to or exposed to Webhook.

Webhook must not obtain its verification key from an untrusted JWT header,
request parameter, or token payload.

## 4. Webhook configuration

The following environment variables configure JWT verification:

- `WEBHOOK_IDENTITY_PUBLIC_KEY_PATH`
- `WEBHOOK_JWT_ISSUER`
- `WEBHOOK_JWT_AUDIENCE`

The accepted algorithm is fixed to RS256 in Webhook configuration.

## 5. Validation requirements

Webhook validates:
- JWT signature.
- Signing algorithm.
- Expiration.
- Issuer.
- Audience.
- Presence of required claims.
- `token_type == access`.
- Canonical UUID format of `sub`.

Invalid, expired, malformed, or incorrectly signed tokens are rejected.

## 6. Token lifetime and revocation

Identity Access Tokens have a 15-minute lifetime.

Logout and password change/reset revoke Refresh Tokens through Identity's
token blacklist.

Already-issued Access Tokens remain valid until expiration.
Webhook does not perform token introspection or immediate Access Token
revocation checks.

## 7. User identity

Webhook does not maintain a duplicate Identity user table.

After successful JWT validation, the authenticated user identity is
represented locally by the UUID contained in `sub`.
