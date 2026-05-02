-- Blood Bridge Database Schema
-- Run this in Supabase SQL Editor

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ===== Blood Banks =====
CREATE TABLE IF NOT EXISTS blood_banks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    registration_id TEXT UNIQUE NOT NULL,
    address TEXT,
    contact TEXT,
    email TEXT,
    license_number TEXT,
    operating_hours TEXT DEFAULT '24/7 Service',
    services_offered JSONB DEFAULT '[]'::jsonb,
    lat DOUBLE PRECISION,
    lng DOUBLE PRECISION,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- ===== Hospitals =====
CREATE TABLE IF NOT EXISTS hospitals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    registration_id TEXT UNIQUE NOT NULL,
    address TEXT,
    contact TEXT,
    email TEXT,
    license_number TEXT,
    specialization TEXT,
    lat DOUBLE PRECISION,
    lng DOUBLE PRECISION,
    nearest_blood_bank_id UUID REFERENCES blood_banks(id),
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- ===== Donors =====
CREATE TABLE IF NOT EXISTS donors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    full_name TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    blood_group TEXT NOT NULL,
    hemoglobin DOUBLE PRECISION,
    date_of_birth DATE,
    gender TEXT,
    weight INTEGER,
    height INTEGER,
    address_line1 TEXT,
    address_line2 TEXT,
    city TEXT,
    state TEXT,
    pincode TEXT,
    lat DOUBLE PRECISION,
    lng DOUBLE PRECISION,
    last_donation_date DATE,
    is_available BOOLEAN DEFAULT true,
    occupation TEXT,
    organization TEXT,
    marital_status TEXT,
    total_donations INTEGER DEFAULT 0,
    emergency_contact_name TEXT,
    emergency_contact_phone TEXT,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- ===== Inventory =====
CREATE TABLE IF NOT EXISTS inventory (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    blood_bank_id UUID NOT NULL REFERENCES blood_banks(id),
    blood_group TEXT NOT NULL,
    units INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE(blood_bank_id, blood_group)
);

-- ===== Requests =====
CREATE TABLE IF NOT EXISTS requests (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    request_code TEXT NOT NULL,
    hospital_id UUID NOT NULL REFERENCES hospitals(id),
    blood_bank_id UUID NOT NULL REFERENCES blood_banks(id),
    blood_group TEXT NOT NULL,
    units_required INTEGER NOT NULL DEFAULT 1,
    urgency TEXT DEFAULT 'medium',
    patient_name TEXT,
    status TEXT DEFAULT 'pending',
    reject_reason TEXT,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- ===== Alerts =====
CREATE TABLE IF NOT EXISTS alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    request_id UUID NOT NULL REFERENCES requests(id),
    blood_bank_id UUID REFERENCES blood_banks(id),
    donor_id UUID NOT NULL REFERENCES donors(id),
    blood_group TEXT NOT NULL,
    units_needed INTEGER DEFAULT 1,
    hospital_name TEXT,
    patient_name TEXT,
    status TEXT DEFAULT 'pending',
    health_form_data JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- ===== Indexes =====
CREATE INDEX IF NOT EXISTS idx_inventory_bb ON inventory(blood_bank_id);
CREATE INDEX IF NOT EXISTS idx_requests_hospital ON requests(hospital_id);
CREATE INDEX IF NOT EXISTS idx_requests_bb ON requests(blood_bank_id);
CREATE INDEX IF NOT EXISTS idx_requests_status ON requests(status);
CREATE INDEX IF NOT EXISTS idx_alerts_donor ON alerts(donor_id);
CREATE INDEX IF NOT EXISTS idx_alerts_request ON alerts(request_id);
CREATE INDEX IF NOT EXISTS idx_alerts_status ON alerts(status);
CREATE INDEX IF NOT EXISTS idx_donors_blood_group ON donors(blood_group);
CREATE INDEX IF NOT EXISTS idx_donors_available ON donors(is_available);

-- ===== RLS Policies (allow service role full access) =====
ALTER TABLE blood_banks ENABLE ROW LEVEL SECURITY;
ALTER TABLE hospitals ENABLE ROW LEVEL SECURITY;
ALTER TABLE donors ENABLE ROW LEVEL SECURITY;
ALTER TABLE inventory ENABLE ROW LEVEL SECURITY;
ALTER TABLE requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE alerts ENABLE ROW LEVEL SECURITY;

-- Service role bypass policies
CREATE POLICY "Service role has full access to blood_banks" ON blood_banks FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Service role has full access to hospitals" ON hospitals FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Service role has full access to donors" ON donors FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Service role has full access to inventory" ON inventory FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Service role has full access to requests" ON requests FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Service role has full access to alerts" ON alerts FOR ALL USING (true) WITH CHECK (true);

-- Anon/authenticated read access for public data
CREATE POLICY "Anon can read blood_banks" ON blood_banks FOR SELECT USING (true);
CREATE POLICY "Anon can read hospitals" ON hospitals FOR SELECT USING (true);
CREATE POLICY "Authenticated can read inventory" ON inventory FOR SELECT USING (true);
