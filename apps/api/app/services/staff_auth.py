from uuid import UUID

from psycopg import AsyncConnection

from app.repositories import staff_users
from app.schemas.staff import StaffAccountStatus, StaffContext


class StaffAccessDeniedError(Exception):
    """The authenticated user has no staff account, or it is not active."""


async def resolve_active_staff(
    conn: AsyncConnection,
    auth_user_id: UUID,
) -> StaffContext:
    staff = await staff_users.get_staff_by_auth_user_id(conn, auth_user_id)

    if staff is None or staff.account_status is not StaffAccountStatus.ACTIVE:
        raise StaffAccessDeniedError

    return staff
