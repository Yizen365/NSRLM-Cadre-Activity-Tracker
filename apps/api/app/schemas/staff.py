from enum import StrEnum
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class StaffRole(StrEnum):
    """Mirrors the nsrlm.staff_role database enum."""

    CLF_MANAGER = "clf_manager"
    AREA_COORDINATOR = "area_coordinator"
    BLOCK_ADMIN = "block_admin"
    STATE_PROJECT_MANAGER = "state_project_manager"
    STATE_ADMIN = "state_admin"


class StaffAccountStatus(StrEnum):
    """Mirrors the nsrlm.staff_account_status database enum."""

    ACTIVE = "active"
    INACTIVE = "inactive"


class StaffContext(BaseModel):
    """A staff account as recorded in the database.

    The organisational scope is block_id, clf_id and thematic_id. Which of them
    are set depends on the role (see chk_staff_scope_by_role).
    """

    model_config = ConfigDict(frozen=True)

    id: UUID
    auth_user_id: UUID
    phone: str
    full_name: str | None
    role: StaffRole
    block_id: UUID | None
    clf_id: UUID | None
    thematic_id: UUID | None
    account_status: StaffAccountStatus


class StaffProfileResponse(BaseModel):
    id: UUID
    phone: str
    full_name: str | None
    role: StaffRole
    block_id: UUID | None
    block_name: str | None
    clf_id: UUID | None
    clf_name: str | None
    thematic_id: UUID | None
    thematic_name: str | None


class StaffListItem(StaffProfileResponse):
    account_status: StaffAccountStatus


class StaffCreate(BaseModel):
    """Fields shared by every new staff account.

    Each role has its own subclass that turns the scope fields it needs into
    required IDs. The others stay None, so sending them is a validation error.
    """

    model_config = ConfigDict(extra="forbid")

    role: StaffRole
    # Same format as chk_staff_users_phone.
    phone: Annotated[str, StringConstraints(pattern=r"^\+[1-9][0-9]{7,14}$")]
    full_name: (
        Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)] | None
    ) = None
    block_id: None = None
    clf_id: None = None
    thematic_id: None = None


class BlockAdminCreate(StaffCreate):
    role: Literal[StaffRole.BLOCK_ADMIN]
    block_id: UUID


class StateProjectManagerCreate(StaffCreate):
    role: Literal[StaffRole.STATE_PROJECT_MANAGER]
    thematic_id: UUID


StaffCreateRequest = Annotated[
    BlockAdminCreate | StateProjectManagerCreate,
    Field(discriminator="role"),
]
