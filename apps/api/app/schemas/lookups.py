from uuid import UUID

from pydantic import BaseModel


class BlockOption(BaseModel):
    id: UUID
    name: str
    district_name: str


class ThematicOption(BaseModel):
    id: UUID
    name: str
