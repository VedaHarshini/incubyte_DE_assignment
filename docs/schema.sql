
-- ==========================================
-- 1. RAW LAYER TABLES
-- Store source data without transformations
-- ==========================================

CREATE TABLE IF NOT EXISTS raw_india (
    ID VARCHAR,
    Name VARCHAR,
    DOB VARCHAR,
    TierCode VARCHAR,
    EnrollmentDate VARCHAR,
    "Individual or Corporate" VARCHAR,
    "Flight Date" VARCHAR
);

CREATE TABLE IF NOT EXISTS raw_usa (
    ID VARCHAR,
    Name VARCHAR,
    TierCode VARCHAR,
    EnrollmentDate VARCHAR,
    FlightDate VARCHAR
);

CREATE TABLE IF NOT EXISTS raw_australia (
    "Unique ID" VARCHAR,
    "Member Name" VARCHAR,
    "Tier Type" VARCHAR,
    "Date of Birth" VARCHAR,
    "Date of Enrollment" VARCHAR,
    "Date of Flight" VARCHAR
);


-- ==========================================
-- 2. COUNTRY-SPECIFIC STAGING TABLES
-- Standardized structure for each country
-- ==========================================

CREATE TABLE IF NOT EXISTS staging_india (
    member_id VARCHAR,
    member_name VARCHAR,
    dob DATE,
    tier_code VARCHAR,
    enrollment_date DATE,
    member_type VARCHAR,
    flight_date DATE,
    country VARCHAR,
    age INTEGER,
    stale_member BOOLEAN
);

CREATE TABLE IF NOT EXISTS staging_usa (
    member_id VARCHAR,
    member_name VARCHAR,
    dob DATE,
    tier_code VARCHAR,
    enrollment_date DATE,
    member_type VARCHAR,
    flight_date DATE,
    country VARCHAR,
    age INTEGER,
    stale_member BOOLEAN
);

CREATE TABLE IF NOT EXISTS staging_australia (
    member_id VARCHAR,
    member_name VARCHAR,
    dob DATE,
    tier_code VARCHAR,
    enrollment_date DATE,
    member_type VARCHAR,
    flight_date DATE,
    country VARCHAR,
    age INTEGER,
    stale_member BOOLEAN
);


-- ==========================================
-- 3. CONSOLIDATED STAGING TABLE
-- Combines records from all countries
-- ==========================================

CREATE TABLE IF NOT EXISTS staging_all (
    member_id VARCHAR,
    member_name VARCHAR,
    dob DATE,
    tier_code VARCHAR,
    enrollment_date DATE,
    member_type VARCHAR,
    flight_date DATE,
    country VARCHAR,
    age INTEGER,
    stale_member BOOLEAN
);


-- ==========================================
-- 4. REJECTED RECORDS TABLE
-- Store records that fail mandatory checks
-- ==========================================

CREATE TABLE IF NOT EXISTS rejected_members (
    member_id VARCHAR,
    member_name VARCHAR,
    country VARCHAR,
    reject_reason VARCHAR
);


-- ==========================================
-- 5. COUNTRY-SPECIFIC TARGET TABLES
-- ==========================================

CREATE TABLE IF NOT EXISTS target_india AS
SELECT * FROM staging_all WHERE 1 = 0;

CREATE TABLE IF NOT EXISTS target_usa AS
SELECT * FROM staging_all WHERE 1 = 0;

CREATE TABLE IF NOT EXISTS target_australia AS
SELECT * FROM staging_all WHERE 1 = 0;


-- ==========================================
-- 6. RAW REDEMPTION JSON TABLE
-- Stores original JSON payload
-- ==========================================

CREATE TABLE IF NOT EXISTS raw_redemptions (
    payload JSON,
    ingestion_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- ==========================================
-- 7. FLATTENED REDEMPTION TRANSACTIONS
-- One row per redemption transaction
-- ==========================================

CREATE TABLE IF NOT EXISTS redemption_transactions (
    member_id VARCHAR,
    feed_date DATE,
    txn_id VARCHAR,
    txn_date DATE,
    partner VARCHAR,
    miles_redeemed INTEGER,
    status VARCHAR
);
