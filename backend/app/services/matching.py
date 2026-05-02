"""
Donor matching engine — uses Supabase REST API via httpx.
Finds eligible donors for a blood request and creates alert rows.
"""
import uuid
from datetime import date, timedelta
from app.core.database import get_client
from app.services.haversine import haversine

# Blood type compatibility: recipient_group -> list of donor groups that can donate to them
COMPATIBLE_DONORS = {
    "O-": ["O-"],
    "O+": ["O-", "O+"],
    "A-": ["O-", "A-"],
    "A+": ["O-", "O+", "A-", "A+"],
    "B-": ["O-", "B-"],
    "B+": ["O-", "O+", "B-", "B+"],
    "AB-": ["O-", "A-", "B-", "AB-"],
    "AB+": ["O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"],
}

MAX_DONOR_DISTANCE_KM = 5.0
MIN_DONATION_GAP_DAYS = 90


async def run_matching(
    request_id: str,
    blood_group: str,
    units_needed: int,
    blood_bank_id: str,
    blood_bank_lat: float,
    blood_bank_lng: float,
    hospital_name: str,
    patient_name: str | None,
    urgency: str,
) -> int:
    """
    Find eligible donors for a blood request and create alert rows.
    Returns the number of alerts created.
    """
    compatible_groups = COMPATIBLE_DONORS.get(blood_group, [blood_group])
    cutoff_date = (date.today() - timedelta(days=MIN_DONATION_GAP_DAYS)).isoformat()

    async with get_client() as client:
        # Query available donors with compatible blood groups
        # PostgREST uses `in` filter with parenthesized list
        groups_filter = ",".join(f'"{g}"' for g in compatible_groups)
        resp = await client.get(
            "/donors",
            params={
                "is_available": "eq.true",
                "blood_group": f"in.({groups_filter})",
                "lat": "not.is.null",
                "lng": "not.is.null",
                "select": "id,blood_group,lat,lng,last_donation_date",
            },
        )
        resp.raise_for_status()
        candidates = resp.json()

        # Get blood bank name
        bb_resp = await client.get(
            "/blood_banks",
            params={"id": f"eq.{blood_bank_id}", "select": "name"},
        )
        bb_resp.raise_for_status()
        bb_data = bb_resp.json()
        bb_name = bb_data[0]["name"] if bb_data else "Unknown Blood Bank"

        alerts_to_create = []
        for donor in candidates:
            # Check 90-day donation gap
            last_donation = donor.get("last_donation_date")
            if last_donation and last_donation > cutoff_date:
                continue

            # Check distance
            distance = haversine(
                donor["lat"], donor["lng"],
                blood_bank_lat, blood_bank_lng,
            )
            if distance > MAX_DONOR_DISTANCE_KM:
                continue

            alerts_to_create.append({
                "id": str(uuid.uuid4()),
                "request_id": str(request_id),
                "blood_bank_id": str(blood_bank_id),
                "donor_id": str(donor["id"]),
                "blood_group": blood_group,
                "units_needed": units_needed,
                "hospital_name": hospital_name,
                "patient_name": patient_name,
                "status": "pending",
            })

        if alerts_to_create:
            resp = await client.post("/alerts", json=alerts_to_create)
            resp.raise_for_status()

        return len(alerts_to_create)
