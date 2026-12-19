-- ============================================================================
-- AI-Based Tamil Nadu Rural Government Scheme Recommender System
-- Production PostgreSQL 16 Relational Schema (database/schema.sql)
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 1. Users & Role-Based Access Control
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone_encrypted TEXT,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(200) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'citizen'
        CHECK (role IN ('citizen', 'verifier', 'admin')),
    preferred_language VARCHAR(10) NOT NULL DEFAULT 'en'
        CHECK (preferred_language IN ('en', 'ta', 'hi')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);

-- 2. Citizen Socio-Economic & Geographic Profile (All 38 TN Districts; No Aadhaar Stored)
CREATE TABLE IF NOT EXISTS citizen_profiles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    age INTEGER CHECK (age IS NULL OR (age >= 0 AND age <= 120)),
    gender VARCHAR(32) CHECK (gender IS NULL OR gender IN ('Male', 'Female', 'Transgender', 'Other')),
    marital_status VARCHAR(40) CHECK (marital_status IS NULL OR marital_status IN ('Single', 'Married', 'Widowed', 'Divorced', 'Deserted')),
    annual_family_income NUMERIC(12, 2) CHECK (annual_family_income IS NULL OR annual_family_income >= 0),
    social_category VARCHAR(32) CHECK (social_category IS NULL OR social_category IN ('General', 'BC', 'BCM', 'MBC', 'DNC', 'SC', 'SCA', 'ST', 'Prefer Not to Say')),
    is_minority BOOLEAN DEFAULT FALSE,
    is_differently_abled BOOLEAN DEFAULT FALSE,
    disability_percentage INTEGER DEFAULT 0 CHECK (disability_percentage >= 0 AND disability_percentage <= 100),
    district VARCHAR(100) NOT NULL DEFAULT 'Chennai',
    taluk VARCHAR(120),
    block VARCHAR(120),
    village VARCHAR(150),
    residence_type VARCHAR(20) NOT NULL DEFAULT 'Rural' CHECK (residence_type IN ('Rural', 'Urban')),
    occupation VARCHAR(100),
    employment_status VARCHAR(64),
    education_level VARCHAR(80),
    is_government_school_student BOOLEAN DEFAULT FALSE,
    is_first_generation_graduate BOOLEAN DEFAULT FALSE,
    family_size INTEGER DEFAULT 1 CHECK (family_size >= 1 AND family_size <= 30),
    ration_card_type VARCHAR(32) CHECK (ration_card_type IS NULL OR ration_card_type IN ('PHH', 'AAY', 'NPHH', 'NPHH-S', 'NPHH-NC', 'None')),
    is_farmer BOOLEAN DEFAULT FALSE,
    land_ownership VARCHAR(40) CHECK (land_ownership IS NULL OR land_ownership IN ('Landowner', 'Small/Marginal Farmer', 'Tenant Farmer', 'Landless')),
    land_area_acres NUMERIC(8, 2) DEFAULT 0 CHECK (land_area_acres >= 0),
    crop_type VARCHAR(120),
    has_livestock_or_fisheries BOOLEAN DEFAULT FALSE,
    housing_status VARCHAR(50) CHECK (housing_status IS NULL OR housing_status IN ('Kutcha/Hut', 'Tiled/Semi-Pucca', 'Own Pucca House', 'Rented', 'Homeless')),
    is_pregnant_or_lactating BOOLEAN DEFAULT FALSE,
    is_widow_or_destitute BOOLEAN DEFAULT FALSE,
    has_girl_child BOOLEAN DEFAULT FALSE,
    has_bank_account BOOLEAN DEFAULT TRUE,
    interests_notes TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_profiles_district ON citizen_profiles(district);
CREATE INDEX IF NOT EXISTS idx_profiles_residence ON citizen_profiles(residence_type);
CREATE INDEX IF NOT EXISTS idx_profiles_occupation ON citizen_profiles(occupation);

-- 3. Household / Family Members for Family Welfare Intelligence
CREATE TABLE IF NOT EXISTS family_members (
    id SERIAL PRIMARY KEY,
    profile_id INTEGER NOT NULL REFERENCES citizen_profiles(id) ON DELETE CASCADE,
    member_name VARCHAR(150) NOT NULL,
    relationship VARCHAR(64) NOT NULL,
    age INTEGER NOT NULL CHECK (age >= 0 AND age <= 120),
    gender VARCHAR(32) NOT NULL,
    marital_status VARCHAR(40) DEFAULT 'Single',
    occupation VARCHAR(100) DEFAULT 'Unemployed',
    employment_status VARCHAR(64) DEFAULT 'Unemployed',
    education_level VARCHAR(80) DEFAULT 'School',
    is_differently_abled BOOLEAN DEFAULT FALSE,
    disability_percentage INTEGER DEFAULT 0,
    is_farmer BOOLEAN DEFAULT FALSE,
    is_pregnant_or_lactating BOOLEAN DEFAULT FALSE,
    is_government_school_student BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_family_profile_id ON family_members(profile_id);

-- 4. Master Verified Government Schemes Repository
CREATE TABLE IF NOT EXISTS schemes (
    id SERIAL PRIMARY KEY,
    scheme_code VARCHAR(64) UNIQUE NOT NULL,
    name_en VARCHAR(300) NOT NULL,
    name_ta VARCHAR(400) NOT NULL,
    description_en TEXT NOT NULL,
    description_ta TEXT NOT NULL,
    department VARCHAR(250) NOT NULL,
    category VARCHAR(100) NOT NULL,
    level VARCHAR(20) NOT NULL CHECK (level IN ('State', 'Central', 'Joint')),
    target_beneficiaries TEXT NOT NULL,
    eligibility_rules JSONB NOT NULL DEFAULT '{}'::jsonb,
    benefits_en TEXT NOT NULL,
    benefits_ta TEXT NOT NULL,
    subsidy_amount_inr NUMERIC(12, 2) DEFAULT 0,
    required_documents JSONB NOT NULL DEFAULT '[]'::jsonb,
    application_procedure_en TEXT NOT NULL,
    application_procedure_ta TEXT NOT NULL,
    official_url TEXT NOT NULL,
    source_url TEXT NOT NULL,
    go_reference VARCHAR(250),
    source_published_date DATE,
    last_verified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    application_status VARCHAR(40) NOT NULL DEFAULT 'Open'
        CHECK (application_status IN ('Open', 'Seasonal', 'Application Closed')),
    verification_status VARCHAR(40) NOT NULL DEFAULT 'Verified'
        CHECK (verification_status IN (
            'Verified',
            'Pending Verification',
            'Conflicting Information',
            'Outdated',
            'Application Closed',
            'Archived'
        )),
    conflict_notes TEXT,
    version_number INTEGER NOT NULL DEFAULT 1,
    is_published BOOLEAN NOT NULL DEFAULT TRUE,
    tags JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_schemes_category ON schemes(category);
CREATE INDEX IF NOT EXISTS idx_schemes_level ON schemes(level);
CREATE INDEX IF NOT EXISTS idx_schemes_verification ON schemes(verification_status);
CREATE INDEX IF NOT EXISTS idx_schemes_rules_gin ON schemes USING GIN (eligibility_rules);

-- 5. Official Government Data Sources Registry
CREATE TABLE IF NOT EXISTS government_sources (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    base_url TEXT UNIQUE NOT NULL,
    department VARCHAR(250) NOT NULL,
    ingestion_method VARCHAR(50) NOT NULL,
    robots_compliant BOOLEAN NOT NULL DEFAULT TRUE,
    last_checked_at TIMESTAMPTZ,
    last_http_status INTEGER,
    health_status VARCHAR(40) NOT NULL DEFAULT 'Healthy',
    notes TEXT
);

-- 6. Historical Scheme Version Snapshots
CREATE TABLE IF NOT EXISTS scheme_versions (
    id SERIAL PRIMARY KEY,
    scheme_id INTEGER NOT NULL REFERENCES schemes(id) ON DELETE CASCADE,
    version_number INTEGER NOT NULL,
    snapshot_json JSONB NOT NULL,
    change_summary TEXT NOT NULL,
    changed_by_user_id INTEGER REFERENCES users(id),
    approved_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 7. Verification Audit History
CREATE TABLE IF NOT EXISTS verification_logs (
    id SERIAL PRIMARY KEY,
    scheme_id INTEGER NOT NULL REFERENCES schemes(id) ON DELETE CASCADE,
    previous_status VARCHAR(40),
    new_status VARCHAR(40) NOT NULL,
    link_reachable BOOLEAN DEFAULT TRUE,
    http_status_code INTEGER,
    conflict_detected BOOLEAN DEFAULT FALSE,
    verification_notes TEXT,
    source_reference TEXT,
    verified_by VARCHAR(120) NOT NULL,
    verified_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 8. Human-in-the-Loop Staged Scheme Updates (Pending Admin Approval)
CREATE TABLE IF NOT EXISTS staged_scheme_updates (
    id SERIAL PRIMARY KEY,
    scheme_id INTEGER REFERENCES schemes(id) ON DELETE SET NULL,
    source_id INTEGER REFERENCES government_sources(id) ON DELETE SET NULL,
    proposed_data JSONB NOT NULL,
    diff_summary JSONB NOT NULL,
    change_type VARCHAR(50) NOT NULL,
    has_material_eligibility_change BOOLEAN NOT NULL DEFAULT TRUE,
    conflict_flag BOOLEAN NOT NULL DEFAULT FALSE,
    raw_excerpt TEXT,
    source_document_url TEXT,
    review_status VARCHAR(32) NOT NULL DEFAULT 'Pending'
        CHECK (review_status IN ('Pending', 'Approved', 'Rejected')),
    reviewer_notes TEXT,
    reviewed_by_user_id INTEGER REFERENCES users(id),
    detected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    reviewed_at TIMESTAMPTZ
);

-- 9. Administrator Notifications
CREATE TABLE IF NOT EXISTS admin_notifications (
    id SERIAL PRIMARY KEY,
    title VARCHAR(250) NOT NULL,
    message TEXT NOT NULL,
    severity VARCHAR(20) NOT NULL DEFAULT 'info'
        CHECK (severity IN ('info', 'warning', 'critical')),
    related_scheme_id INTEGER REFERENCES schemes(id) ON DELETE SET NULL,
    related_staged_id INTEGER REFERENCES staged_scheme_updates(id) ON DELETE SET NULL,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 10. Saved & Recently Viewed Schemes
CREATE TABLE IF NOT EXISTS saved_schemes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    scheme_id INTEGER NOT NULL REFERENCES schemes(id) ON DELETE CASCADE,
    saved_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, scheme_id)
);

CREATE TABLE IF NOT EXISTS viewed_schemes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    scheme_id INTEGER NOT NULL REFERENCES schemes(id) ON DELETE CASCADE,
    viewed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 11. Recommendation Analytics Logs (Privacy-Safe Aggregated Tracking)
CREATE TABLE IF NOT EXISTS recommendation_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    district VARCHAR(100) NOT NULL,
    residence_type VARCHAR(20) NOT NULL,
    eligible_count INTEGER NOT NULL DEFAULT 0,
    potentially_eligible_count INTEGER NOT NULL DEFAULT 0,
    requires_info_count INTEGER NOT NULL DEFAULT 0,
    top_category VARCHAR(100),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
