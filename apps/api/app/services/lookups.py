from psycopg import AsyncConnection

from app.repositories import blocks, thematics
from app.schemas.lookups import BlockOption, ThematicOption


async def get_block_options(conn: AsyncConnection) -> list[BlockOption]:
    return await blocks.list_active_blocks(conn)


async def get_thematic_options(conn: AsyncConnection) -> list[ThematicOption]:
    return await thematics.list_active_thematics(conn)
