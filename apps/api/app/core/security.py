"""Verification of Supabase-issued access tokens.

Tokens are verified against the project's public signing keys (JWKS), so the
API never needs a shared JWT secret or the service-role key to authenticate.
"""

from functools import lru_cache
from uuid import UUID

import jwt
from jwt import PyJWKClient

from app.core.config import get_settings

# Asymmetric algorithms only. The algorithm must never be taken from the token.
ALLOWED_ALGORITHMS = ["ES256", "RS256"]
AUDIENCE = "authenticated"
CLOCK_SKEW_SECONDS = 10
JWKS_TIMEOUT_SECONDS = 5


class InvalidTokenError(Exception):
    """The access token is malformed, expired, or not issued by our project."""


class SigningKeysUnavailableError(Exception):
    """The signing keys could not be loaded, so no token can be verified."""


def _issuer() -> str:
    base_url = get_settings().supabase_url.get_secret_value().rstrip("/")
    return f"{base_url}/auth/v1"


@lru_cache
def get_jwks_client() -> PyJWKClient:
    # Caches the key set and rate-limits refreshes for unknown key IDs.
    return PyJWKClient(
        f"{_issuer()}/.well-known/jwks.json",
        timeout=JWKS_TIMEOUT_SECONDS,
    )


def verify_access_token(token: str) -> UUID:
    """Verify a Supabase access token and return its Supabase Auth user ID.

    Blocking: may fetch the signing keys over HTTP. Call it from a worker thread.
    """
    try:
        signing_key = get_jwks_client().get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            signing_key,
            algorithms=ALLOWED_ALGORITHMS,
            audience=AUDIENCE,
            issuer=_issuer(),
            leeway=CLOCK_SKEW_SECONDS,
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
        return UUID(claims["sub"])
    except (jwt.PyJWKClientConnectionError, jwt.PyJWKSetError) as exc:
        raise SigningKeysUnavailableError from exc
    except (jwt.PyJWTError, ValueError) as exc:
        raise InvalidTokenError from exc
