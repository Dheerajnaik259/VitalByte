from fastapi import APIRouter, HTTPException
from app.core.database import get_client

router = APIRouter(prefix="/api/blood-banks", tags=["Blood Banks"])


@router.post("")
async def create_blood_bank(data: dict):
    """Register a new blood bank."""
    async with get_client() as client:
        resp = await client.post("/blood_banks", json=data)
        if resp.status_code == 409:
            raise HTTPException(400, "Blood bank with this registration ID already exists")
        resp.raise_for_status()
        result = resp.json()
        return result[0] if isinstance(result, list) else result


@router.get("")
async def list_blood_banks():
    """Get all blood banks."""
    async with get_client() as client:
        resp = await client.get("/blood_banks", params={"select": "*", "order": "created_at.desc"})
        resp.raise_for_status()
        return resp.json()


@router.get("/{bb_id}")
async def get_blood_bank(bb_id: str):
    """Get a single blood bank by ID."""
    async with get_client() as client:
        resp = await client.get("/blood_banks", params={"id": f"eq.{bb_id}", "select": "*"})
        resp.raise_for_status()
        data = resp.json()
        if not data:
            raise HTTPException(404, "Blood bank not found")
        return data[0]


@router.patch("/{bb_id}")
async def update_blood_bank(bb_id: str, data: dict):
    """Update a blood bank."""
    async with get_client() as client:
        resp = await client.patch(
            "/blood_banks",
            params={"id": f"eq.{bb_id}"},
            json=data,
        )
        resp.raise_for_status()
        result = resp.json()
        return result[0] if result else {"message": "Updated"}
