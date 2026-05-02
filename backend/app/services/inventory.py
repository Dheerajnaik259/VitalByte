"""
Inventory service — uses Supabase REST API via httpx.
"""
from app.core.database import get_client


def compute_status_label(units: int) -> str:
    """Compute inventory status label based on unit count."""
    if units >= 10:
        return "SUFFICIENT"
    elif units >= 1:
        return "LOW STOCK"
    else:
        return "CRITICAL"


async def get_inventory_for_blood_bank(blood_bank_id: str) -> list[dict]:
    """Get all 8 blood group inventory rows for a blood bank with status labels."""
    async with get_client() as client:
        resp = await client.get(
            "/inventory",
            params={
                "blood_bank_id": f"eq.{blood_bank_id}",
                "select": "*",
                "order": "blood_group.asc",
            },
        )
        resp.raise_for_status()
        rows = resp.json()
        for row in rows:
            row["status_label"] = compute_status_label(row.get("units", 0))
        return rows


async def deduct_inventory(blood_bank_id: str, blood_group: str, units: int) -> dict | None:
    """
    Deduct units from inventory.
    Returns updated inventory dict or None if insufficient.
    """
    async with get_client() as client:
        # First, get current inventory
        resp = await client.get(
            "/inventory",
            params={
                "blood_bank_id": f"eq.{blood_bank_id}",
                "blood_group": f"eq.{blood_group}",
                "select": "*",
            },
        )
        resp.raise_for_status()
        rows = resp.json()

        if not rows or rows[0].get("units", 0) < units:
            return None

        current_units = rows[0]["units"]
        new_units = max(0, current_units - units)

        # Update
        resp = await client.patch(
            "/inventory",
            params={
                "blood_bank_id": f"eq.{blood_bank_id}",
                "blood_group": f"eq.{blood_group}",
            },
            json={"units": new_units},
        )
        resp.raise_for_status()
        result = resp.json()

        if result:
            result[0]["status_label"] = compute_status_label(new_units)
            return result[0]
        return {"blood_group": blood_group, "units": new_units, "status_label": compute_status_label(new_units)}


async def increment_inventory(blood_bank_id: str, blood_group: str, units: int) -> dict | None:
    """Add units to inventory after donation."""
    async with get_client() as client:
        # Get current
        resp = await client.get(
            "/inventory",
            params={
                "blood_bank_id": f"eq.{blood_bank_id}",
                "blood_group": f"eq.{blood_group}",
                "select": "*",
            },
        )
        resp.raise_for_status()
        rows = resp.json()

        if not rows:
            return None

        new_units = rows[0]["units"] + units

        # Update
        resp = await client.patch(
            "/inventory",
            params={
                "blood_bank_id": f"eq.{blood_bank_id}",
                "blood_group": f"eq.{blood_group}",
            },
            json={"units": new_units},
        )
        resp.raise_for_status()
        result = resp.json()

        if result:
            result[0]["status_label"] = compute_status_label(new_units)
            return result[0]
        return {"blood_group": blood_group, "units": new_units, "status_label": compute_status_label(new_units)}
