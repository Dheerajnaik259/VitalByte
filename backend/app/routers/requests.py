import uuid
import random
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.core.database import get_client
from app.services.haversine import haversine
from app.services.inventory import deduct_inventory
from app.services.matching import run_matching

router = APIRouter(prefix="/api/requests", tags=["Requests"])


def generate_request_code() -> str:
    """Generate a unique request code like REQ-2025-0514."""
    now = datetime.utcnow()
    return f"REQ-{now.year}-{random.randint(1000, 9999):04d}"


@router.get("")
async def get_requests(
    blood_bank_id: Optional[str] = None,
    hospital_id: Optional[str] = None,
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 10,
):
    """Get requests with optional filters and pagination."""
    params = {
        "select": "*,hospitals(name),blood_banks(name)",
        "order": "created_at.desc",
    }

    if blood_bank_id:
        params["blood_bank_id"] = f"eq.{blood_bank_id}"
    if hospital_id:
        params["hospital_id"] = f"eq.{hospital_id}"
    if status:
        params["status"] = f"eq.{status}"

    # Pagination via Range header
    start = (page - 1) * page_size
    end = start + page_size - 1

    async with get_client() as client:
        # Get total count
        count_headers = {**client.headers, "Prefer": "count=exact", "Range-Unit": "items"}
        count_resp = await client.get(
            "/requests",
            params={k: v for k, v in params.items() if k != "select"} | {"select": "id"},
            headers=count_headers,
        )
        count_resp.raise_for_status()
        content_range = count_resp.headers.get("content-range", "0-0/0")
        total = int(content_range.split("/")[-1]) if "/" in content_range else len(count_resp.json())

        # Get paginated data
        resp = await client.get(
            "/requests",
            params=params,
            headers={**client.headers, "Range": f"{start}-{end}"},
        )
        resp.raise_for_status()
        items = resp.json()

        # Flatten nested joins
        enriched = []
        for item in items:
            hospital_data = item.pop("hospitals", None)
            bb_data = item.pop("blood_banks", None)
            item["hospital_name"] = hospital_data.get("name") if hospital_data else None
            item["blood_bank_name"] = bb_data.get("name") if bb_data else None
            enriched.append(item)

        return {"items": enriched, "total": total, "page": page, "page_size": page_size}


@router.get("/{request_id}")
async def get_request(request_id: str):
    """Get a single request by ID."""
    async with get_client() as client:
        resp = await client.get(
            "/requests",
            params={
                "id": f"eq.{request_id}",
                "select": "*,hospitals(name),blood_banks(name)",
            },
        )
        resp.raise_for_status()
        data = resp.json()
        if not data:
            raise HTTPException(404, "Request not found")

        item = data[0]
        hospital_data = item.pop("hospitals", None)
        bb_data = item.pop("blood_banks", None)
        item["hospital_name"] = hospital_data.get("name") if hospital_data else None
        item["blood_bank_name"] = bb_data.get("name") if bb_data else None
        return item


@router.post("", status_code=201)
async def create_request(data: dict):
    """Create a new blood request from a hospital."""
    hospital_id = data.get("hospital_id")
    blood_group = data.get("blood_group")
    units_required = data.get("units_required", 1)
    urgency = data.get("urgency", "medium")
    patient_name = data.get("patient_name")

    if not hospital_id or not blood_group:
        raise HTTPException(400, "hospital_id and blood_group are required")

    async with get_client() as client:
        # Get hospital coordinates
        h_resp = await client.get("/hospitals", params={"id": f"eq.{hospital_id}", "select": "*"})
        h_resp.raise_for_status()
        hospitals = h_resp.json()
        if not hospitals:
            raise HTTPException(404, "Hospital not found")
        hospital = hospitals[0]

        # Get all active blood banks
        bb_resp = await client.get("/blood_banks", params={"is_active": "eq.true", "select": "*"})
        bb_resp.raise_for_status()
        blood_banks = bb_resp.json()
        if not blood_banks:
            raise HTTPException(404, "No active blood banks found")

        # Find nearest blood bank using Haversine
        nearest_bb = None
        min_distance = float("inf")
        for bb in blood_banks:
            if bb.get("lat") and bb.get("lng") and hospital.get("lat") and hospital.get("lng"):
                dist = haversine(hospital["lat"], hospital["lng"], bb["lat"], bb["lng"])
                if dist < min_distance:
                    min_distance = dist
                    nearest_bb = bb

        if not nearest_bb:
            nearest_bb = blood_banks[0]

        # Create the request
        req_data = {
            "id": str(uuid.uuid4()),
            "request_code": generate_request_code(),
            "hospital_id": hospital_id,
            "blood_bank_id": nearest_bb["id"],
            "blood_group": blood_group,
            "units_required": units_required,
            "urgency": urgency,
            "patient_name": patient_name,
            "status": "pending",
        }
        resp = await client.post("/requests", json=req_data)
        resp.raise_for_status()
        result = resp.json()
        created = result[0] if isinstance(result, list) else result
        created["hospital_name"] = hospital["name"]
        created["blood_bank_name"] = nearest_bb["name"]
        return created


@router.patch("/{request_id}/approve")
async def approve_request(request_id: str):
    """Approve a blood request — deducts from inventory."""
    async with get_client() as client:
        # Get request
        resp = await client.get("/requests", params={"id": f"eq.{request_id}", "select": "*"})
        resp.raise_for_status()
        data = resp.json()
        if not data:
            raise HTTPException(404, "Request not found")
        req = data[0]

        # Deduct inventory
        inv_result = await deduct_inventory(req["blood_bank_id"], req["blood_group"], req["units_required"])
        if inv_result is None:
            raise HTTPException(409, "Insufficient inventory")

        # Update status
        resp = await client.patch(
            "/requests",
            params={"id": f"eq.{request_id}"},
            json={"status": "approved"},
        )
        resp.raise_for_status()

        return {"message": "Request approved", "request_id": request_id, "status": "approved"}


async def _run_matching_background(
    request_id, blood_group, units, bb_id, bb_lat, bb_lng, hospital_name, patient_name, urgency
):
    """Background task wrapper for matching engine."""
    await run_matching(
        request_id, blood_group, units,
        bb_id, bb_lat, bb_lng,
        hospital_name, patient_name, urgency,
    )


@router.patch("/{request_id}/reject")
async def reject_request(
    request_id: str,
    background_tasks: BackgroundTasks,
    reject_reason: str = "",
):
    """Reject a request — sets to in_queue and triggers donor matching."""
    async with get_client() as client:
        # Get request
        resp = await client.get("/requests", params={"id": f"eq.{request_id}", "select": "*"})
        resp.raise_for_status()
        data = resp.json()
        if not data:
            raise HTTPException(404, "Request not found")
        req = data[0]

        # Update to in_queue
        existing_reason = req.get("reject_reason", "") or ""
        new_reason = f"{existing_reason} | {reject_reason}" if existing_reason else reject_reason
        resp = await client.patch(
            "/requests",
            params={"id": f"eq.{request_id}"},
            json={"status": "in_queue", "reject_reason": new_reason},
        )
        resp.raise_for_status()

        # Get blood bank for matching
        bb_resp = await client.get(
            "/blood_banks",
            params={"id": f"eq.{req['blood_bank_id']}", "select": "id,name,lat,lng"},
        )
        bb_resp.raise_for_status()
        bb_data = bb_resp.json()

        # Get hospital name
        h_resp = await client.get(
            "/hospitals",
            params={"id": f"eq.{req['hospital_id']}", "select": "name"},
        )
        h_resp.raise_for_status()
        h_data = h_resp.json()

        if bb_data and bb_data[0].get("lat") and bb_data[0].get("lng"):
            bb = bb_data[0]
            background_tasks.add_task(
                _run_matching_background,
                req["id"], req["blood_group"], req["units_required"],
                bb["id"], bb["lat"], bb["lng"],
                h_data[0]["name"] if h_data else "Unknown Hospital",
                req.get("patient_name"),
                req.get("urgency", "medium"),
            )

        return {"message": "Request rejected, matching donors", "request_id": request_id, "status": "in_queue"}
