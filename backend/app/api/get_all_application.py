from fastapi import APIRouter, HTTPException
from app.Database.firebase_db import get_all_applications


router = APIRouter(
    prefix="/get_all_application",
    tags=["get_all_application"],
)


@router.get("/get_all_application")
async def get_applications():
    try:
        applications = get_all_applications()

        return {
            "success": True,
            "count": len(applications),
            "applications": applications
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )