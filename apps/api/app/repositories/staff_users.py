from collections.abc import Iterable
from uuid import UUID

from psycopg import AsyncConnection
from psycopg.rows import class_row, scalar_row

from app.schemas.staff import (
    StaffContext,
    StaffCreate,
    StaffListItem,
    StaffProfileResponse,
    StaffRole,
)


async def get_staff_by_auth_user_id(
    conn: AsyncConnection,
    auth_user_id: UUID,
) -> StaffContext | None:
    query = """
        SELECT
            id,
            auth_user_id,
            phone,
            full_name,
            role,
            block_id,
            clf_id,
            thematic_id,
            account_status
        FROM nsrlm.staff_users
        WHERE auth_user_id = %s;
    """

    async with conn.cursor(row_factory=class_row(StaffContext)) as cur:
        await cur.execute(query, (auth_user_id,))
        return await cur.fetchone()


async def get_staff_profile(
    conn: AsyncConnection,
    staff_id: UUID,
) -> StaffProfileResponse | None:
    query = """
        SELECT
            s.id,
            s.phone,
            s.full_name,
            s.role,
            s.block_id,
            b.name AS block_name,
            s.clf_id,
            c.name AS clf_name,
            s.thematic_id,
            t.name AS thematic_name
        FROM nsrlm.staff_users s
        LEFT JOIN nsrlm.blocks b ON b.id = s.block_id
        LEFT JOIN nsrlm.clfs c ON c.id = s.clf_id
        LEFT JOIN nsrlm.thematics t ON t.id = s.thematic_id
        WHERE s.id = %s;
    """

    async with conn.cursor(row_factory=class_row(StaffProfileResponse)) as cur:
        await cur.execute(query, (staff_id,))
        return await cur.fetchone()


async def list_staff_by_roles(
    conn: AsyncConnection,
    roles: Iterable[StaffRole],
) -> list[StaffListItem]:
    query = """
        SELECT
            s.id,
            s.phone,
            s.full_name,
            s.role,
            s.block_id,
            b.name AS block_name,
            s.clf_id,
            c.name AS clf_name,
            s.thematic_id,
            t.name AS thematic_name,
            s.account_status
        FROM nsrlm.staff_users s
        LEFT JOIN nsrlm.blocks b ON b.id = s.block_id
        LEFT JOIN nsrlm.clfs c ON c.id = s.clf_id
        LEFT JOIN nsrlm.thematics t ON t.id = s.thematic_id
        WHERE s.role = ANY(%s::nsrlm.staff_role[])
        ORDER BY s.account_status, s.role, b.name, t.name, s.created_at;
    """

    async with conn.cursor(row_factory=class_row(StaffListItem)) as cur:
        await cur.execute(query, ([role.value for role in roles],))
        return await cur.fetchall()


async def insert_staff(
    conn: AsyncConnection,
    staff: StaffCreate,
    auth_user_id: UUID,
    created_by_staff_id: UUID,
) -> UUID:
    query = """
        INSERT INTO nsrlm.staff_users (
            auth_user_id,
            phone,
            full_name,
            role,
            block_id,
            clf_id,
            thematic_id,
            account_status,
            created_by_staff_id
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, 'active', %s)
        RETURNING id;
    """

    async with conn.cursor(row_factory=scalar_row) as cur:
        await cur.execute(
            query,
            (
                auth_user_id,
                staff.phone,
                staff.full_name,
                staff.role.value,
                staff.block_id,
                staff.clf_id,
                staff.thematic_id,
                created_by_staff_id,
            ),
        )
        return await cur.fetchone()
