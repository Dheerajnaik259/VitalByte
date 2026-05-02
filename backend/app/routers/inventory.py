from fastapi import APIRouter, HTTPException
from app.core.database import get_client

router = APIRouter(prefix="/api/inventory", tags=["Inventory"])


def compute_status(units: int) -> str:
    if units <= 2:
        return "critical"
    elif units < 10:
        return "low_stock"
    return "sufficient"


@router.get("/{bb_id}")
async def get_inventory(bb_id: str):
    """Get inventory for a blood bank with status labels."""
    async with get_client() as client:
        resp = await client.get(
            "/inventory",
            params={"blood_bank_id": f"eq.{bb_id}", "select": "*", "order": "blood_group.asc"},
        )
        resp.raise_for_status()
        items = resp.json()
        for item in items:
            item["status_label"] = compute_status(item.get("units", 0))
        return items


@router.patch("/{bb_id}/{blood_group}")
async def update_inventory(bb_id: str, blood_group: str, data: dict):
    """Update inventory units for a specific blood group."""
    async with get_client() as client:
        units = data.get("units", 0)
        resp = await client.patch(
            "/inventory",
            params={
                "blood_bank_id": f"eq.{bb_id}",
                "blood_group": f"eq.{blood_group}",
            },
            json={"units": units, "updated_at": "now()"},
        )
        resp.raise_for_status()
        result = resp.json()
        if result:
            result[0]["status_label"] = compute_status(units)
            return result[0]
        return {"message": "Updated"}
