from uuid import UUID

from psycopg import AsyncConnection
from psycopg.rows import class_row

from app.schemas.lookups import BlockOption


async def list_active_blocks(conn: AsyncConnection) -> list[BlockOption]:
    query = """
        SELECT b.id, b.name, d.name AS district_name
        FROM nsrlm.blocks b
        JOIN nsrlm.districts d ON d.id = b.district_id
        WHERE b.is_active
        ORDER BY d.name, b.name;
    """

    async with conn.cursor(row_factory=class_row(BlockOption)) as cur:
        await cur.execute(query)
        return await cur.fetchall()


async def is_active_block(conn: AsyncConnection, block_id: UUID) -> bool:
    query = "SELECT 1 FROM nsrlm.blocks WHERE id = %s AND is_active;"

    async with conn.cursor() as cur:
        await cur.execute(query, (block_id,))
        return await cur.fetchone() is not None
