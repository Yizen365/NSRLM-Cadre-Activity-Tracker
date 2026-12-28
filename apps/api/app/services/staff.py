from uuid import UUID, uuid4

from psycopg import AsyncConnection
from psycopg.errors import UniqueViolation

from app.core.auth_admin import AuthAdmin, PhoneAlreadyRegisteredError
from app.repositories import blocks, staff_users, thematics
from app.schemas.staff import (
    StaffContext,
    StaffCreate,
    StaffListItem,
    StaffProfileResponse,
    StaffRole,
)

# Which accounts each role creates and manages (docs/workflows/staff_registration.md).
MANAGED_ROLES = {
    StaffRole.STATE_ADMIN: (StaffRole.BLOCK_ADMIN, StaffRole.STATE_PROJECT_MANAGER),
}

CONFLICT_MESSAGES = {
    "ux_staff_users_phone_active": "This phone number already has an active staff account.",
    "ux_staff_block_admin_active": "This block already has an active Block Admin.",
    "ux_staff_spm_active": "This thematic already has an active State Project Manager.",
}


class RoleNotManagedError(Exception):
    """The staff member may not manage accounts with the requested role."""


class StaffConflictError(Exception):
    """The account cannot be created. The message is safe to show to staff."""


async def get_profile(
    conn: AsyncConnection,
    staff_id: UUID,
) -> StaffProfileResponse | None:
    return await staff_users.get_staff_profile(conn, staff_id)


async def list_managed_staff(
    conn: AsyncConnection,
    manager: StaffContext,
) -> list[StaffListItem]:
    return await staff_users.list_staff_by_roles(conn, MANAGED_ROLES[manager.role])


async def create_staff(
    conn: AsyncConnection,
    auth_admin: AuthAdmin,
    creator: StaffContext,
    staff: StaffCreate,
) -> StaffProfileResponse:
    """Create a staff account together with its Supabase Auth user."""
    if staff.role not in MANAGED_ROLES.get(creator.role, ()):
        raise RoleNotManagedError

    await _check_scope_is_active(conn, staff)

    # The row is inserted first but committed last, so database conflicts are
    # found before an auth user exists.
    auth_user_id = uuid4()
    try:
        staff_id = await staff_users.insert_staff(
            conn, staff, auth_user_id, creator.id
        )
    except UniqueViolation as exc:
        message = CONFLICT_MESSAGES.get(exc.diag.constraint_name or "")
        if message is None:
            raise
        raise StaffConflictError(message) from exc

    try:
        await auth_admin.create_phone_user(auth_user_id, staff.phone)
        # Commit here: get_db only commits after the response has been sent.
        await conn.commit()
    except PhoneAlreadyRegisteredError as exc:
        raise StaffConflictError(
            "This phone number is already registered for sign-in "
            "and cannot be used for a new staff account."
        ) from exc
    except Exception:
        # Also covers a timeout, where the user may have been created anyway.
        await auth_admin.discard_user(auth_user_id)
        raise

    return await staff_users.get_staff_profile(conn, staff_id)


async def _check_scope_is_active(conn: AsyncConnection, staff: StaffCreate) -> None:
    if staff.block_id and not await blocks.is_active_block(conn, staff.block_id):
        raise StaffConflictError("The selected block is not available.")

    if staff.thematic_id and not await thematics.is_active_thematic(
        conn, staff.thematic_id
    ):
        raise StaffConflictError("The selected thematic is not available.")
