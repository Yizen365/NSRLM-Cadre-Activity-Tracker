from psycopg import AsyncConnection


async def get_village_by_id(
    conn: AsyncConnection,
    village_id: str,
):
    query = """
        SELECT
            id,
            block_id,
            gram_panchayat_id,
            name,
            is_active
        FROM nsrlm.villages
        WHERE id = %s;
    """

    async with conn.cursor() as cur:
        await cur.execute(query, (village_id,))
        return await cur.fetchone()