from fastapi import APIRouter, HTTPException
from app.core.database import get_client
from app.core.auth import get_current_user
from fastapi import Depends

router = APIRouter(prefix="/api/donors", tags=["Donors"])


@router.post("")
async def create_donor(data: dict):
    """Create a donor profile after signup."""
    async with get_client() as client:
        resp = await client.post("/donors", json=data)
        if resp.status_code == 409:
            raise HTTPException(400, "Donor profile already exists")
        resp.raise_for_status()
        result = resp.json()
        return result[0] if isinstance(result, list) else result


@router.get("/me")
async def get_my_profile(user_id: str = Depends(get_current_user)):
    """Get the authenticated donor's profile."""
    async with get_client() as client:
        resp = await client.get("/donors", params={"id": f"eq.{user_id}", "select": "*"})
        resp.raise_for_status()
        data = resp.json()
        if not data:
            raise HTTPException(404, "Donor profile not found")
        return data[0]


@router.patch("/me")
async def update_my_profile(data: dict, user_id: str = Depends(get_current_user)):
    """Update the authenticated donor's profile."""
    async with get_client() as client:
        resp = await client.patch(
            "/donors",
            params={"id": f"eq.{user_id}"},
            json=data,
        )
        resp.raise_for_status()
        result = resp.json()
        return result[0] if result else {"message": "Updated"}


@router.patch("/me/availability")
async def toggle_availability(data: dict, user_id: str = Depends(get_current_user)):
    """Toggle donor availability."""
    async with get_client() as client:
        resp = await client.patch(
            "/donors",
            params={"id": f"eq.{user_id}"},
            json={"is_available": data.get("is_available", True)},
        )
        resp.raise_for_status()
        result = resp.json()
        return result[0] if result else {"message": "Updated"}
