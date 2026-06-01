# 🏛️ Enterprise KYC Data Quality & Scorecard Architecture

**End-to-End Relational Data Governance Pipeline**

This project focuses on building a strict, high-integrity Data Quality (DQ) pipeline for customer onboarding. It covers the complete enterprise Data Governance lifecycle—from handling 500,000 messy KYC (Know Your Customer) records in memory, actively quarantining anomalies (Shift-Left Data Quality), to executing strict relational table constraints in PostgreSQL, and delivering a real-time aggregated view for Power BI executive dashboards.

### 📌 Project Workflow

Synthetic Messy Data Gen (NumPy) ➡️ Programmatic DQ Quarantine (Pandas/Regex) ➡️ Relational DB Ingestion (SQLAlchemy/PostgreSQL) ➡️ Physical Constraints (SQL DDL) ➡️ Executive Dashboard Engine (SQL Views + Power BI)

---

### 📊 Dataset Information

* **Data Scale & Generation:** Generated **500,000** synthetic KYC onboarding applications utilizing NumPy to simulate unstructured, messy human data entry (e.g., negative incomes, malformed emails, invalid phone numbers).
* **PII & Risk Schema:** Filtered and engineered data into core compliance dimensions: `app_id`, `cust_name`, `email_addr`, `phone_num`, and `annual_inc`.
* **Stored in:** PostgreSQL (On-Premise Relational Database Architecture)

---

### 🔧 Steps Involved

#### 1. Ingestion & "Shift-Left" Data Quality Profiling (Python)

* **Anomaly Quarantining:** Executed strict data quality vectorization before database insertion. Utilized Regex patterns to intercept bad emails and isolated impossible values (negative income) into a separate Pandas quarantine dataframe to protect downstream credit risk models.
* **Audit Metadata Injection:** Generated automated `processed_at` timestamps and dynamically appended a `failure_reason` string (e.g., "NEGATIVE_OR_ZERO_INCOME") to every quarantined row to establish absolute data lineage.
* **Optimized Database Transfer:** Serialized data streams directly into PostgreSQL using Python's `SQLAlchemy`, effectively splitting the workflow into clean production tables and dead-letter quarantine tables.

#### 2. The Relational Governance Core (PostgreSQL DDL)

* **Physical Database Constraints:** Engineered robust SQL DDL `CREATE TABLE` statements layered with absolute physical constraints. Applied `CHECK (annual_inc > 0)` and `UNIQUE` constraints so that even if the Python layer fails, the database engine will actively reject data corruption.
* **Standardized Formatting:** Adopted strict corporate naming conventions (`app_id`, `annual_inc`) to optimize the schema for enterprise readability and downstream BI ingestion.

#### 3. The Executive BI Dashboard Engine (SQL Views)

* **Analytical Pre-Aggregation:** Authored an advanced SQL view (`v_exec_dq_scorecard`) to calculate the "Data Health Percentage" entirely on the backend database server. 
* **BI Optimization:** By aggregating the metrics in PostgreSQL, Power BI is relieved of heavy DAX computations, ensuring the dashboard loads instantly for executive leadership via DirectQuery.

---

### 📈 Operational Governance & Insights

* **Proactive Anomaly Isolation:** Successfully identified and isolated thousands of injected PII anomalies (bad emails, missing data) early in the pipeline, ensuring the final database remained 100% compliant with KYC regulations.
* **Data Lineage Tracking:** Proven audit capability—the pipeline meticulously tracks exactly *why* a customer application failed the pipeline via the `failure_reason` classification.
* **Executive Visibility:** Established a highly governed Single Source of Truth that allows the C-Suite to monitor real-time data decay without exposing the raw PII table to frontend BI developers.

---

### 🚀 Tools & Technologies

* **Data Engineering:** Python (Pandas, NumPy, SQLAlchemy, Regex)
* **Database Engine:** PostgreSQL (Relational Database Management System)
* **Querying Languages:** PostgreSQL, Data Definition Language (DDL)
* **Visualization:** Power BI (DirectQuery, Dashboard Design)

---

### 🧠 Core Engineering Learnings (Challenges Overcome)

1. **Dashboard Compute Bottlenecks (BI Optimization):** * *Issue:* Initial designs forced Power BI to ingest all 500,000 rows to calculate the quarantine ratios using DAX, causing severe memory footprint issues on the reporting server.
* *Resolution:* Shifted the computational load to the backend by engineering a pre-aggregated PostgreSQL View (`v_exec_dq_scorecard`), allowing Power BI to query a single lightweight row of metrics.

2. **The "Silent Failure" Exploit (Data Integrity):** * *Issue:* Depending solely on Python Pandas for data validation left the database vulnerable; if a data engineer manually ran an `INSERT` statement in pgAdmin, they could bypass the Python rules entirely.
* *Resolution:* Enforced "Defense in Depth" by hardcoding absolute physical constraints (`CHECK`, `NOT NULL`, `UNIQUE`) directly into the PostgreSQL DDL. This ensures the database engine serves as an impenetrable final gatekeeper for data quality.