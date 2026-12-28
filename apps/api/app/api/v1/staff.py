from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from psycopg import AsyncConnection

from app.core.auth_admin import AuthAdmin, AuthAdminUnavailableError
from app.db.dependencies import get_db
from app.dependencies.auth import CurrentStaff, require_roles
from app.dependencies.auth_admin import get_auth_admin
from app.schemas.staff import (
    StaffContext,
    StaffCreateRequest,
    StaffListItem,
    StaffProfileResponse,
)
from app.services import staff as staff_service

router = APIRouter(prefix="/staff", tags=["staff"])

StaffManager = Annotated[
    StaffContext, Depends(require_roles(*staff_service.MANAGED_ROLES))
]


@router.get("/me", response_model=StaffProfileResponse)
async def get_my_profile(
    staff: CurrentStaff,
    conn: Annotated[AsyncConnection, Depends(get_db)],
) -> StaffProfileResponse:
    profile = await staff_service.get_profile(conn, staff.id)

    if profile is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Staff account not found")

    return profile


@router.get("", response_model=list[StaffListItem])
async def list_staff(
    manager: StaffManager,
    conn: Annotated[AsyncConnection, Depends(get_db)],
) -> list[StaffListItem]:
    """List the accounts the signed-in staff member manages."""
    return await staff_service.list_managed_staff(conn, manager)


@router.post(
    "", response_model=StaffProfileResponse, status_code=status.HTTP_201_CREATED
)
async def create_staff(
    new_staff: StaffCreateRequest,
    manager: StaffManager,
    conn: Annotated[AsyncConnection, Depends(get_db)],
    auth_admin: Annotated[AuthAdmin, Depends(get_auth_admin)],
) -> StaffProfileResponse:
    try:
        return await staff_service.create_staff(conn, auth_admin, manager, new_staff)
    except staff_service.RoleNotManagedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "Insufficient permissions"
        ) from exc
    except staff_service.StaffConflictError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc
    except AuthAdminUnavailableError as exc:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, "The account could not be created"
        ) from exc
