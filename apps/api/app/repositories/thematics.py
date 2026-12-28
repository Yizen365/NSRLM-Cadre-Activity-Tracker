from uuid import UUID

from psycopg import AsyncConnection
from psycopg.rows import class_row

from app.schemas.lookups import ThematicOption


async def list_active_thematics(conn: AsyncConnection) -> list[ThematicOption]:
    query = """
        SELECT id, name
        FROM nsrlm.thematics
        WHERE is_active
        ORDER BY display_order, name;
    """

    async with conn.cursor(row_factory=class_row(ThematicOption)) as cur:
        await cur.execute(query)
        return await cur.fetchall()


async def is_active_thematic(conn: AsyncConnection, thematic_id: UUID) -> bool:
    query = "SELECT 1 FROM nsrlm.thematics WHERE id = %s AND is_active;"

    async with conn.cursor() as cur:
        await cur.execute(query, (thematic_id,))
        return await cur.fetchone() is not None
