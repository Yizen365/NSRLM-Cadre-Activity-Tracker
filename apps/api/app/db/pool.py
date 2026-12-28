from psycopg_pool import AsyncConnectionPool
from psycopg.rows import dict_row

from app.core.config import get_settings


settings = get_settings()

pool = AsyncConnectionPool(
    conninfo=settings.supabase_database_url.get_secret_value(),
    min_size=2,
    max_size=10,
    open=False,
    kwargs={
        "row_factory": dict_row,
    },
)


async def open_pool():
    await pool.open()
    await pool.wait()


async def close_pool():
    await pool.close()