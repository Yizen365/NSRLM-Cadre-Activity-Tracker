"""Authentication and authorization dependencies for protected endpoints.

    async def endpoint(staff: CurrentStaff): ...

    @router.post("/tasks", dependencies=[Depends(require_roles(StaffRole.STATE_ADMIN))])

    async def endpoint(
        staff: Annotated[StaffContext, Depends(require_roles(StaffRole.BLOCK_ADMIN))],
    ): ...
"""

from collections.abc import Awaitable, Callable
from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from psycopg import AsyncConnection

from app.core.security import (
    InvalidTokenError,
    SigningKeysUnavailableError,
    verify_access_token,
)
from app.db.dependencies import get_db
from app.schemas.staff import StaffContext, StaffRole
from app.services.staff_auth import StaffAccessDeniedError, resolve_active_staff

bearer_scheme = HTTPBearer(
    auto_error=False,
    description="Supabase access token",
)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


# Deliberately not async: FastAPI runs it in a worker thread, because verifying
# a token may block on fetching the signing keys.
def get_auth_user_id(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(bearer_scheme)
    ],
) -> UUID:
    """Return the Supabase Auth user ID from a verified access token."""
    if credentials is None:
        raise _unauthorized("Not authenticated")

    try:
        return verify_access_token(credentials.credentials)
    except InvalidTokenError as exc:
        raise _unauthorized("Invalid or expired access token") from exc
    except SigningKeysUnavailableError as exc:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Authentication is temporarily unavailable",
        ) from exc


# auth_user_id comes first so that unauthenticated requests are rejected before
# a database connection is taken from the pool.
async def get_current_staff(
    auth_user_id: Annotated[UUID, Depends(get_auth_user_id)],
    conn: Annotated[AsyncConnection, Depends(get_db)],
) -> StaffContext:
    """Return the active staff account of the authenticated user."""
    try:
        return await resolve_active_staff(conn, auth_user_id)
    except StaffAccessDeniedError as exc:
        # Same response for unknown and inactive accounts.
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "No active staff account",
        ) from exc


CurrentStaff = Annotated[StaffContext, Depends(get_current_staff)]


def require_roles(
    *roles: StaffRole,
) -> Callable[[StaffContext], Awaitable[StaffContext]]:
    """Build a dependency that only admits staff holding one of the roles."""
    if not roles:
        raise ValueError("require_roles needs at least one role")

    async def check_role(staff: CurrentStaff) -> StaffContext:
        if staff.role not in roles:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                "Insufficient permissions",
            )
        return staff

    return check_role
