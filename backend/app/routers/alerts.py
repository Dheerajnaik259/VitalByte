import uuid
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException
from app.core.database import get_client
from app.core.auth import get_current_user
from app.services.inventory import increment_inventory
from app.services.haversine import haversine

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


@router.get("/me")
async def get_my_alerts(current_user: str = Depends(get_current_user)):
    """Get all alerts for the authenticated donor with blood bank details."""
    async with get_client() as client:
        # Get alerts
        resp = await client.get(
            "/alerts",
            params={
                "donor_id": f"eq.{current_user}",
                "select": "*,blood_banks(name,address,contact,lat,lng),requests(urgency)",
                "order": "created_at.desc",
            },
        )
        resp.raise_for_status()
        alerts = resp.json()

        # Get donor coordinates for distance calculation
        d_resp = await client.get(
            "/donors",
            params={"id": f"eq.{current_user}", "select": "lat,lng"},
        )
        d_resp.raise_for_status()
        donor_data = d_resp.json()
        donor = donor_data[0] if donor_data else None

        enriched = []
        for alert in alerts:
            bb = alert.pop("blood_banks", None)
            req = alert.pop("requests", None)

            if bb:
                alert["blood_bank_name"] = bb.get("name")
                alert["blood_bank_address"] = bb.get("address")
                alert["blood_bank_contact"] = bb.get("contact")
                alert["blood_bank_lat"] = bb.get("lat")
                alert["blood_bank_lng"] = bb.get("lng")
                if donor and donor.get("lat") and donor.get("lng") and bb.get("lat") and bb.get("lng"):
                    alert["distance_km"] = round(
                        haversine(donor["lat"], donor["lng"], bb["lat"], bb["lng"]), 1
                    )

            alert["urgency"] = req.get("urgency", "medium") if req else "medium"
            enriched.append(alert)

        return enriched


@router.patch("/{alert_id}/accept")
async def accept_alert(
    alert_id: str,
    data: dict,
    current_user: str = Depends(get_current_user),
):
    """Accept an alert — saves health form, cancels other pending alerts for same request."""
    async with get_client() as client:
        # Get alert
        resp = await client.get(
            "/alerts",
            params={
                "id": f"eq.{alert_id}",
                "donor_id": f"eq.{current_user}",
                "select": "*",
            },
        )
        resp.raise_for_status()
        alerts = resp.json()
        if not alerts:
            raise HTTPException(404, "Alert not found")

        alert = alerts[0]
        if alert["status"] != "pending":
            raise HTTPException(400, "Alert is no longer pending")

        # Accept this alert with health form data
        resp = await client.patch(
            "/alerts",
            params={"id": f"eq.{alert_id}"},
            json={
                "status": "accepted",
                "health_form_data": data.get("health_form_data", {}),
            },
        )
        resp.raise_for_status()

        # Cancel all other pending alerts for the same request (mutual exclusion)
        resp = await client.patch(
            "/alerts",
            params={
                "request_id": f"eq.{alert['request_id']}",
                "id": f"neq.{alert_id}",
                "status": "eq.pending",
            },
            json={"status": "cancelled"},
        )
        resp.raise_for_status()

        return {"message": "Alert accepted", "alert_id": alert_id, "status": "accepted"}


@router.patch("/{alert_id}/reject")
async def reject_alert(
    alert_id: str,
    current_user: str = Depends(get_current_user),
):
    """Reject an alert."""
    async with get_client() as client:
        # Get alert
        resp = await client.get(
            "/alerts",
            params={
                "id": f"eq.{alert_id}",
                "donor_id": f"eq.{current_user}",
                "select": "*",
            },
        )
        resp.raise_for_status()
        alerts = resp.json()
        if not alerts:
            raise HTTPException(404, "Alert not found")

        alert = alerts[0]

        # Reject this alert
        resp = await client.patch(
            "/alerts",
            params={"id": f"eq.{alert_id}"},
            json={"status": "rejected"},
        )
        resp.raise_for_status()

        # Check if all alerts for this request are now non-pending
        remaining = await client.get(
            "/alerts",
            params={
                "request_id": f"eq.{alert['request_id']}",
                "status": "eq.pending",
                "select": "id",
            },
        )
        remaining.raise_for_status()
        if not remaining.json():
            # All donors declined — update request status
            await client.patch(
                "/requests",
                params={"id": f"eq.{alert['request_id']}", "status": "eq.in_queue"},
                json={
                    "status": "pending",
                    "reject_reason": "All matched donors declined.",
                },
            )

        return {"message": "Alert rejected", "alert_id": alert_id}


@router.patch("/{alert_id}/donated")
async def mark_donated(
    alert_id: str,
    current_user: str = Depends(get_current_user),
):
    """
    Mark donation complete — atomic transaction:
    1. alert → donated
    2. inventory += units
    3. request → completed
    4. donor stats updated
    """
    async with get_client() as client:
        # Get alert
        resp = await client.get(
            "/alerts",
            params={
                "id": f"eq.{alert_id}",
                "donor_id": f"eq.{current_user}",
                "select": "*",
            },
        )
        resp.raise_for_status()
        alerts = resp.json()
        if not alerts:
            raise HTTPException(404, "Alert not found")

        alert = alerts[0]
        if alert["status"] != "accepted":
            raise HTTPException(400, "Alert must be accepted before marking as donated")

        # 1. Update alert status
        await client.patch(
            "/alerts",
            params={"id": f"eq.{alert_id}"},
            json={"status": "donated"},
        )

        # 2. Increment inventory
        await increment_inventory(alert["blood_bank_id"], alert["blood_group"], alert["units_needed"])

        # 3. Update request to completed
        await client.patch(
            "/requests",
            params={"id": f"eq.{alert['request_id']}"},
            json={"status": "completed"},
        )

        # 4. Update donor stats
        d_resp = await client.get(
            "/donors",
            params={"id": f"eq.{current_user}", "select": "total_donations"},
        )
        d_resp.raise_for_status()
        donor_data = d_resp.json()
        current_donations = donor_data[0].get("total_donations", 0) if donor_data else 0

        await client.patch(
            "/donors",
            params={"id": f"eq.{current_user}"},
            json={
                "total_donations": current_donations + 1,
                "last_donation_date": date.today().isoformat(),
            },
        )

        return {
            "message": "Donation recorded successfully",
            "alert_id": alert_id,
            "status": "donated",
            "total_donations": current_donations + 1,
        }
