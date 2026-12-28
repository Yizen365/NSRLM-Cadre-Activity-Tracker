from collections.abc import AsyncIterator

from psycopg import AsyncConnection

from app.db.pool import pool


async def get_db() -> AsyncIterator[AsyncConnection]:
    async with pool.connection() as conn:
        yield conn