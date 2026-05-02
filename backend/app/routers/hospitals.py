from fastapi import APIRouter, HTTPException
from app.core.database import get_client

router = APIRouter(prefix="/api/hospitals", tags=["Hospitals"])


@router.post("")
async def create_hospital(data: dict):
    """Register a new hospital."""
    async with get_client() as client:
        resp = await client.post("/hospitals", json=data)
        if resp.status_code == 409:
            raise HTTPException(400, "Hospital with this registration ID already exists")
        resp.raise_for_status()
        result = resp.json()
        return result[0] if isinstance(result, list) else result


@router.get("")
async def list_hospitals():
    """Get all hospitals."""
    async with get_client() as client:
        resp = await client.get("/hospitals", params={"select": "*", "order": "created_at.desc"})
        resp.raise_for_status()
        return resp.json()


@router.get("/{hospital_id}")
async def get_hospital(hospital_id: str):
    """Get a single hospital by ID."""
    async with get_client() as client:
        resp = await client.get("/hospitals", params={"id": f"eq.{hospital_id}", "select": "*"})
        resp.raise_for_status()
        data = resp.json()
        if not data:
            raise HTTPException(404, "Hospital not found")
        return data[0]


@router.patch("/{hospital_id}")
async def update_hospital(hospital_id: str, data: dict):
    """Update a hospital."""
    async with get_client() as client:
        resp = await client.patch(
            "/hospitals",
            params={"id": f"eq.{hospital_id}"},
            json=data,
        )
        resp.raise_for_status()
        result = resp.json()
        return result[0] if result else {"message": "Updated"}
