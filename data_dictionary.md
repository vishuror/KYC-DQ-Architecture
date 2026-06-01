# Data Dictionary: KYC Data Quality Engine/Scorecard

This document tracks the schema, data quality rules, and security policies for the KYC Onboarding pipeline. Quarantined anomalous operational data (negative incomes, malformed emails) are filtered from the raw payload via Python to enforce strict Data Quality. The remaining columns are ingested into a hardened PostgreSQL database.
Important step before anything......

# Governance Security Tiers:

1. PUBLIC: General operational data. No access restrictions.
2. INTERNAL: Business-sensitive application metrics. Available only to authenticated risk teams.
3. RESTRICTED_PII: Highly sensitive identifiers (Emails, Phone Numbers). Quarantined at the base-table level and MUST be strictly regulated via database roles.

---

---

# BASE TABLE: verified_kyc_profiles

```text
Access Control: Full SELECT/INSERT access restricted to the backend Service Account. Business analysts query downstream views, not the base table.

Columns:

    app_id (String) -> INTERNAL: Primary Key identifier for the application.

    cust_name (String) -> RESTRICTED_PII: High-cardinality PII identifier.

    email_addr (String) -> RESTRICTED_PII: Contact dimension. DB constraint physically enforces '@' presence.

    annual_inc (Numeric) -> INTERNAL: Core target for negative-value quarantine. DB constraint enforces > 0.

    processed_at (Timestamp) -> PUBLIC: Execution time for audit lineage.


| Source Column | Target DB Column | Data Type | Governance Tier | Business Definition |
| --- ----------| ---------------- | --------- | --------------- | ------------------- |
| application_id | app_id | VARCHAR(50) | Internal | Unique alphanumeric application key. Primary Key. |
| customer_name | cust_name | VARCHAR(100)| RESTRICTED_PII | Full legal name of the applicant. |
| email_address | email_addr | VARCHAR(255)| RESTRICTED_PII | Contact email. Constrained via CHECK (email LIKE '%@%.%'). |
| phone_number | phone_num | VARCHAR(15) | RESTRICTED_PII | 10-digit standardized contact number. |
| annual_income | annual_inc | NUMERIC | Internal | Declared income. Constrained via CHECK (annual_inc > 0). |


# SECURE CONSUMPTION LAYER: v_exec_dq_scorecard

Access Control: SELECT access granted ONLY to data_governance_execs and powerbi_service_account.

Columns:

    verified_apps -> INTERNAL (Derived Metric: Total count of clean base table rows)

    flagged_apps -> INTERNAL (Derived Metric: Total count of dead-letter quarantine rows)

    total_processed -> INTERNAL (Derived Metric: verified_apps + flagged_apps)

    data_health_pct -> INTERNAL (Derived Metric: Percentage score of clean data vs total data)
