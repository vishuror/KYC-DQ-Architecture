

-- 1. The Clean Production Table
CREATE TABLE IF NOT EXISTS verified_kyc_profiles (
    app_id VARCHAR(50) PRIMARY KEY,
    cust_name VARCHAR(100) NOT NULL,
    email_addr VARCHAR(255) NOT NULL UNIQUE,
    phone_num VARCHAR(15) NOT NULL,
    annual_inc NUMERIC(12, 2) NOT NULL,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- HARD CONSTRAINTS: DB will physically reject corrupt data 
    CONSTRAINT chk_positive_income CHECK (annual_inc > 0),
    CONSTRAINT chk_email_structure CHECK (email_addr LIKE '%@%.%')
);

-- 2. The Dead-Letter / Quarantine Table for Data Stewards
CREATE TABLE IF NOT EXISTS quarantined_kyc_records (
    audit_id SERIAL PRIMARY KEY,
    app_id VARCHAR(50),
    cust_name VARCHAR(100),
    email_addr VARCHAR(255),
    phone_num VARCHAR(15),
    annual_inc NUMERIC(12, 2),
    failure_reason VARCHAR(100), -- Used for Power BI Pareto charts
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);