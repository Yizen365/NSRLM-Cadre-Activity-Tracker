from uuid import UUID

from pydantic import BaseModel


class VillageResponse(BaseModel):
    id: UUID
    block_id: UUID
    gram_panchayat_id: UUID
    name: str
    is_active: bool