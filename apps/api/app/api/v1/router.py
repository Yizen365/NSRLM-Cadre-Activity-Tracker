from fastapi import APIRouter

from app.api.v1 import lookups, staff

router = APIRouter()

router.include_router(staff.router)
router.include_router(lookups.router)
