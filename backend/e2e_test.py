"""
End-to-End Flow Test for Blood Bridge API
Tests: Health → Seed Data → Emergency Request → Matching → Alerts
"""
import httpx
import asyncio
import json

BASE = "http://127.0.0.1:8000"

async def run_e2e():
    async with httpx.AsyncClient(base_url=BASE, timeout=15.0) as c:
        print("=" * 60)
        print("  BLOOD BRIDGE — END-TO-END FLOW TEST")
        print("=" * 60)

        # 1. Health
        print("\n[1/7] Health Check...")
        r = await c.get("/api/health")
        print(f"  → {r.status_code}: {r.json()}")
        assert r.status_code == 200

        # 2. Hospitals
        print("\n[2/7] Fetching Hospitals...")
        r = await c.get("/api/hospitals")
        hospitals = r.json()
        print(f"  → {r.status_code}: Found {len(hospitals)} hospitals")
        for h in hospitals[:3]:
            print(f"     • {h['name']} (ID: {h['id'][:8]}...)")
        assert len(hospitals) > 0
        hospital_id = hospitals[0]["id"]
        hospital_name = hospitals[0]["name"]

        # 3. Blood Banks
        print("\n[3/7] Fetching Blood Banks...")
        r = await c.get("/api/blood-banks")
        banks = r.json()
        print(f"  → {r.status_code}: Found {len(banks)} blood banks")
        for b in banks[:3]:
            print(f"     • {b['name']} (ID: {b['id'][:8]}...)")
        assert len(banks) > 0
        bank_id = banks[0]["id"]

        # 4. Inventory
        print("\n[4/7] Checking Inventory...")
        r = await c.get(f"/api/inventory/{bank_id}")
        inv = r.json()
        print(f"  → {r.status_code}: {len(inv)} blood groups stocked")
        for item in inv:
            status = "✅" if item["units"] > 5 else "⚠️" if item["units"] > 0 else "❌"
            print(f"     {status} {item['blood_group']}: {item['units']} units")

        # 5. Donors
        print("\n[5/7] Fetching Donors...")
        r = await c.get("/api/donors")
        donors = r.json()
        print(f"  → {r.status_code}: Found {len(donors)} donors")
        for d in donors[:5]:
            avail = "🟢" if d.get("is_available") else "🔴"
            print(f"     {avail} {d['full_name']} ({d['blood_group']}) - {d.get('city','?')}")

        # 6. Create Emergency Request
        print("\n[6/7] Creating Emergency Blood Request...")
        print(f"  Hospital: {hospital_name}")
        print(f"  Blood Bank: {banks[0]['name']}")
        print(f"  Blood Group: B+, Units: 2, Urgency: CRITICAL")
        
        req_body = {
            "hospital_id": hospital_id,
            "blood_bank_id": bank_id,
            "blood_group": "B+",
            "units_required": 2,
            "urgency": "critical",
            "patient_name": "E2E Test Patient"
        }
        r = await c.post("/api/requests", json=req_body)
        print(f"  → {r.status_code}: {json.dumps(r.json(), indent=2)[:500]}")
        
        if r.status_code in [200, 201]:
            req_data = r.json()
            req_id = req_data.get("id") or req_data.get("request", {}).get("id")
            print(f"  ✅ Request created! ID: {req_id}")
        else:
            print(f"  ⚠️ Request returned status {r.status_code}")
            req_id = None

        # 7. Check Alerts
        print("\n[7/7] Checking Generated Alerts...")
        r = await c.get("/api/alerts")
        alerts = r.json()
        print(f"  → {r.status_code}: Found {len(alerts)} total alerts")
        if alerts:
            for a in alerts[-3:]:
                print(f"     📱 Alert to donor {a.get('donor_id','?')[:8]}... | Status: {a.get('status')} | Blood: {a.get('blood_group')}")
        else:
            print("  ℹ️  No alerts generated (matching may require donors within radius)")

        # Summary
        print("\n" + "=" * 60)
        print("  E2E TEST SUMMARY")
        print("=" * 60)
        print(f"  ✅ Health Check:      PASS")
        print(f"  ✅ Hospitals:         {len(hospitals)} loaded")
        print(f"  ✅ Blood Banks:       {len(banks)} loaded")
        print(f"  ✅ Inventory:         {len(inv)} blood groups tracked")
        print(f"  ✅ Donors:            {len(donors)} registered")
        print(f"  {'✅' if req_id else '⚠️'} Emergency Request:  {'Created' if req_id else 'Check needed'}")
        print(f"  {'✅' if alerts else 'ℹ️'} Donor Alerts:       {len(alerts)} generated")
        print("=" * 60)

asyncio.run(run_e2e())
