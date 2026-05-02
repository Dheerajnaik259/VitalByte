"""
Seed demo data using Supabase REST API.
"""
import uuid
from datetime import date, datetime
from app.core.database import get_client


async def seed_if_empty():
    """Seed demo data if the database is empty."""
    async with get_client() as client:
        # Check if data already exists
        resp = await client.get("/hospitals", params={"select": "id", "limit": "1"})
        if resp.status_code == 200 and resp.json():
            print("Database already seeded, skipping.")
            return

        print("Seeding database with demo data...")

        # ===== Blood Banks =====
        bb1_id = str(uuid.uuid4())
        bb2_id = str(uuid.uuid4())
        bb3_id = str(uuid.uuid4())
        bb4_id = str(uuid.uuid4())
        bb5_id = str(uuid.uuid4())

        blood_banks = [
            {"id": bb1_id, "name": "Rotary TTK Blood Bank", "registration_id": "KA-BLR-BB-2015-001",
             "address": "New Thippasandra Main Road, HAL 3rd Stage, Bengaluru 560075",
             "contact": "+91 80 2529 3486", "email": "info@rotaryttkbloodbank.com",
             "license_number": "BLD/KA/2015/00123", "operating_hours": "24/7 Service",
             "services_offered": ["Whole Blood", "Platelets", "Plasma", "Red Cells"],
             "lat": 12.9610, "lng": 77.6503, "is_active": True},
            {"id": bb2_id, "name": "Karnataka Red Cross Blood Bank", "registration_id": "KA-BLR-BB-2010-002",
             "address": "#1/1, KSFC Building, Thimmaiah Road, Vasantha Nagar, Bengaluru 560052",
             "contact": "+91 80 2235 0384", "email": "info@redcrossbloodbank.org",
             "license_number": "BLD/KA/2010/00089", "operating_hours": "24/7 Service",
             "services_offered": ["Whole Blood", "Platelets", "Plasma"],
             "lat": 12.9898, "lng": 77.5928, "is_active": True},
            {"id": bb3_id, "name": "Jeeva Voluntary Blood Bank", "registration_id": "KA-BLR-BB-2018-003",
             "address": "7, 2nd Main, Chamarajapet, Bengaluru 560018",
             "contact": "+91 80 2661 0202", "email": "jeevabloodbank@gmail.com",
             "license_number": "BLD/KA/2018/00201", "operating_hours": "24/7 Service",
             "services_offered": ["Whole Blood", "Platelets"],
             "lat": 12.9596, "lng": 77.5698, "is_active": True},
            {"id": bb4_id, "name": "Lions Club Blood Bank", "registration_id": "KA-BLR-BB-2012-004",
             "address": "No. 45, Millers Road, Vasanth Nagar, Bengaluru 560052",
             "contact": "+91 80 2228 4455", "email": "lionsbloodbank@gmail.com",
             "license_number": "BLD/KA/2012/00156", "operating_hours": "10 AM - 8 PM",
             "services_offered": ["Whole Blood", "Red Cells"],
             "lat": 12.9920, "lng": 77.5890, "is_active": True},
            {"id": bb5_id, "name": "Bangalore Baptist Blood Bank", "registration_id": "KA-BLR-BB-2014-005",
             "address": "Bellary Road, Hebbal, Bengaluru 560024",
             "contact": "+91 80 2204 3257", "email": "bloodbank@baptisthospital.in",
             "license_number": "BLD/KA/2014/00178", "operating_hours": "24/7 Service",
             "services_offered": ["Whole Blood", "Platelets", "Plasma", "Red Cells"],
             "lat": 13.0358, "lng": 77.5970, "is_active": True},
        ]
        resp = await client.post("/blood_banks", json=blood_banks)
        resp.raise_for_status()
        print("  [OK] Blood banks seeded")

        # ===== Hospitals =====
        h1_id = str(uuid.uuid4())
        h2_id = str(uuid.uuid4())
        h3_id = str(uuid.uuid4())
        h4_id = str(uuid.uuid4())
        h5_id = str(uuid.uuid4())

        hospitals = [
            {"id": h1_id, "name": "Fortis Hospital", "registration_id": "KA-BLR-H-2016-0101",
             "address": "154/9, Bannerghatta Road, Opposite IIM-B, Bengaluru 560076",
             "contact": "+91 80 6621 4444", "email": "info@fortishospital.com",
             "license_number": "MED/KA/2016/0101", "specialization": "Super Specialty",
             "lat": 12.8901, "lng": 77.5973, "nearest_blood_bank_id": bb1_id},
            {"id": h2_id, "name": "Manipal Hospital", "registration_id": "KA-BLR-H-2016-0312",
             "address": "98, HAL Old Airport Road, Kodihalli, Bengaluru 560017",
             "contact": "+91 80 2502 4444", "email": "info@manipalhospital.com",
             "license_number": "MED/KA/2016/0312", "specialization": "Super Specialty",
             "lat": 12.9616, "lng": 77.6484, "nearest_blood_bank_id": bb1_id},
            {"id": h3_id, "name": "Apollo Hospital", "registration_id": "KA-BLR-H-2015-0205",
             "address": "154/11, Bannerghatta Road, Panduranga Nagar, Bengaluru 560076",
             "contact": "+91 80 2630 4050", "email": "info@apollohospital.com",
             "license_number": "MED/KA/2015/0205", "specialization": "Multi Specialty",
             "lat": 12.8890, "lng": 77.5968, "nearest_blood_bank_id": bb1_id},
            {"id": h4_id, "name": "Sakra World Hospital", "registration_id": "KA-BLR-H-2017-0418",
             "address": "Outer Ring Road, Bellandur, Bengaluru 560103",
             "contact": "+91 80 4969 4969", "email": "info@sakraworldhospital.com",
             "license_number": "MED/KA/2017/0418", "specialization": "Multi Specialty",
             "lat": 12.9256, "lng": 77.6781, "nearest_blood_bank_id": bb1_id},
            {"id": h5_id, "name": "Bangalore Baptist Hospital", "registration_id": "KA-BLR-H-2014-0567",
             "address": "Bellary Road, Hebbal, Bengaluru 560024",
             "contact": "+91 80 2204 0700", "email": "info@baptisthospital.in",
             "license_number": "MED/KA/2014/0567", "specialization": "General Hospital",
             "lat": 13.0358, "lng": 77.5970, "nearest_blood_bank_id": bb2_id},
        ]
        resp = await client.post("/hospitals", json=hospitals)
        resp.raise_for_status()
        print("  ✅ Hospitals seeded")

        # ===== Inventory (8 blood groups per blood bank) =====
        blood_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        inventory_data = {
            bb1_id: [16, 2, 10, 2, 6, 4, 13, 11],
            bb2_id: [12, 3, 8, 1, 4, 2, 15, 9],
            bb3_id: [9, 1, 7, 3, 5, 1, 10, 6],
            bb4_id: [14, 4, 11, 2, 7, 3, 12, 8],
            bb5_id: [10, 2, 9, 1, 3, 0, 11, 7],
        }

        inventory_rows = []
        for bb_id_key, units_list in inventory_data.items():
            for i, bg in enumerate(blood_groups):
                inventory_rows.append({
                    "id": str(uuid.uuid4()),
                    "blood_bank_id": bb_id_key,
                    "blood_group": bg,
                    "units": units_list[i],
                })
        resp = await client.post("/inventory", json=inventory_rows)
        resp.raise_for_status()
        print("  ✅ Inventory seeded")

        # ===== Demo Donors =====
        donors = [
            {"id": str(uuid.uuid4()), "full_name": "Arjun Mehta", "phone": "+91 98765 43210",
             "blood_group": "B+", "hemoglobin": 14.2, "date_of_birth": "2001-02-15",
             "gender": "Male", "weight": 68, "height": 175,
             "address_line1": "123 Green Park Road", "city": "Bengaluru", "state": "Karnataka", "pincode": "560001",
             "lat": 12.9650, "lng": 77.6450, "last_donation_date": "2025-02-15",
             "occupation": "Software Engineer", "organization": "Infosys", "marital_status": "Single",
             "total_donations": 6, "is_available": True},
            {"id": str(uuid.uuid4()), "full_name": "Priya Sharma", "phone": "+91 98765 43211",
             "blood_group": "O+", "hemoglobin": 13.5, "date_of_birth": "1998-07-22",
             "gender": "Female", "weight": 58, "height": 162,
             "address_line1": "45 MG Road", "city": "Bengaluru", "state": "Karnataka", "pincode": "560042",
             "lat": 12.9716, "lng": 77.6196, "last_donation_date": "2024-11-10",
             "occupation": "Doctor", "total_donations": 4, "is_available": True},
            {"id": str(uuid.uuid4()), "full_name": "Rahul Kumar", "phone": "+91 98765 43212",
             "blood_group": "A+", "hemoglobin": 15.0, "date_of_birth": "1995-03-10",
             "gender": "Male", "weight": 75, "height": 180,
             "address_line1": "78 Koramangala", "city": "Bengaluru", "state": "Karnataka", "pincode": "560034",
             "lat": 12.9352, "lng": 77.6245,
             "occupation": "Teacher", "total_donations": 0, "is_available": True},
            {"id": str(uuid.uuid4()), "full_name": "Neha Verma", "phone": "+91 98765 43213",
             "blood_group": "AB-", "hemoglobin": 12.8, "date_of_birth": "1999-11-05",
             "gender": "Female", "weight": 55, "height": 160,
             "address_line1": "12 Indiranagar", "city": "Bengaluru", "state": "Karnataka", "pincode": "560038",
             "lat": 12.9784, "lng": 77.6408, "last_donation_date": "2024-08-20",
             "occupation": "Designer", "total_donations": 2, "is_available": True},
            {"id": str(uuid.uuid4()), "full_name": "Vikram Singh", "phone": "+91 98765 43214",
             "blood_group": "O-", "hemoglobin": 14.8, "date_of_birth": "1993-05-18",
             "gender": "Male", "weight": 82, "height": 178,
             "address_line1": "34 Whitefield", "city": "Bengaluru", "state": "Karnataka", "pincode": "560066",
             "lat": 12.9698, "lng": 77.7500, "last_donation_date": "2025-01-05",
             "occupation": "Engineer", "total_donations": 8, "is_available": True},
        ]
        resp = await client.post("/donors", json=donors)
        resp.raise_for_status()
        print("  ✅ Donors seeded")

        # ===== Demo Requests =====
        demo_requests = [
            {"id": str(uuid.uuid4()), "request_code": "REQ-2025-0512", "hospital_id": h1_id,
             "blood_bank_id": bb1_id, "blood_group": "A+", "units_required": 2,
             "urgency": "high", "status": "pending", "patient_name": "Rahul Sharma"},
            {"id": str(uuid.uuid4()), "request_code": "REQ-2025-0511", "hospital_id": h2_id,
             "blood_bank_id": bb1_id, "blood_group": "O-", "units_required": 1,
             "urgency": "medium", "status": "pending", "patient_name": "Neha Verma"},
            {"id": str(uuid.uuid4()), "request_code": "REQ-2025-0510", "hospital_id": h3_id,
             "blood_bank_id": bb1_id, "blood_group": "B+", "units_required": 3,
             "urgency": "high", "status": "approved"},
            {"id": str(uuid.uuid4()), "request_code": "REQ-2025-0509", "hospital_id": h4_id,
             "blood_bank_id": bb1_id, "blood_group": "AB-", "units_required": 2,
             "urgency": "critical", "status": "completed"},
            {"id": str(uuid.uuid4()), "request_code": "REQ-2025-0508", "hospital_id": h5_id,
             "blood_bank_id": bb1_id, "blood_group": "A-", "units_required": 1,
             "urgency": "low", "status": "cancelled"},
            {"id": str(uuid.uuid4()), "request_code": "REQ-2025-0507", "hospital_id": h2_id,
             "blood_bank_id": bb1_id, "blood_group": "O+", "units_required": 2,
             "urgency": "medium", "status": "completed"},
            {"id": str(uuid.uuid4()), "request_code": "REQ-2025-0506", "hospital_id": h3_id,
             "blood_bank_id": bb2_id, "blood_group": "B-", "units_required": 3,
             "urgency": "high", "status": "completed"},
        ]
        resp = await client.post("/requests", json=demo_requests)
        resp.raise_for_status()
        print("  ✅ Requests seeded")

        print("Seed data inserted successfully!")
