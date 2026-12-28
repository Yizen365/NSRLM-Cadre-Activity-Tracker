"""Active reference data for selection fields. Available to all staff."""

from typing import Annotated

from fastapi import APIRouter, Depends
from psycopg import AsyncConnection

from app.db.dependencies import get_db
from app.dependencies.auth import get_current_staff
from app.schemas.lookups import BlockOption, ThematicOption
from app.services.lookups import get_block_options, get_thematic_options

router = APIRouter(tags=["lookups"], dependencies=[Depends(get_current_staff)])


@router.get("/blocks", response_model=list[BlockOption])
async def list_blocks(
    conn: Annotated[AsyncConnection, Depends(get_db)],
) -> list[BlockOption]:
    return await get_block_options(conn)


@router.get("/thematics", response_model=list[ThematicOption])
async def list_thematics(
    conn: Annotated[AsyncConnection, Depends(get_db)],
) -> list[ThematicOption]:
    return await get_thematic_options(conn)
