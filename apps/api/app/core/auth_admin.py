"""Administration of Supabase Auth users with the server-side secret key."""

import logging
from uuid import UUID

from supabase_auth.errors import AuthError

from app.core.config import get_settings
from supabase import AsyncClient, AsyncClientOptions, acreate_client

logger = logging.getLogger(__name__)


class PhoneAlreadyRegisteredError(Exception):
    """Another Supabase Auth user already has this phone number."""


class AuthAdminUnavailableError(Exception):
    """Supabase Auth rejected the request or could not be reached."""


class AuthAdmin:
    def __init__(self, client: AsyncClient):
        self._admin = client.auth.admin

    async def create_phone_user(self, user_id: UUID, phone: str) -> None:
        """Create a user who can sign in by OTP with an already confirmed phone."""
        try:
            await self._admin.create_user(
                {"id": str(user_id), "phone": phone, "phone_confirm": True}
            )
        except AuthError as exc:
            if exc.code == "phone_exists":
                raise PhoneAlreadyRegisteredError from exc
            logger.error("Creating auth user %s failed: %s", user_id, exc.code)
            raise AuthAdminUnavailableError from exc

    async def discard_user(self, user_id: UUID) -> None:
        """Best-effort removal of a user whose staff account was not saved."""
        try:
            await self._admin.delete_user(str(user_id))
        except AuthError as exc:
            if exc.code != "user_not_found":
                logger.error("Auth user %s may be orphaned: %s", user_id, exc.code)


async def create_auth_admin() -> AuthAdmin:
    settings = get_settings()
    client = await acreate_client(
        settings.supabase_url.get_secret_value(),
        settings.supabase_secret_key.get_secret_value(),
        AsyncClientOptions(auto_refresh_token=False, persist_session=False),
    )
    return AuthAdmin(client)
