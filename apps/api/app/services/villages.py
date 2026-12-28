from psycopg import AsyncConnection

from app.repositories import villages


async def get_village(
    conn: AsyncConnection,
    village_id: str,
):
    return await villages.get_village_by_id(
        conn,
        village_id,
    )