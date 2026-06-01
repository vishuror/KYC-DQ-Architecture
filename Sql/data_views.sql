
/* View 1: Executive Data Health Scorecard
   Desc: Pre-aggregates the overall data health percentage so the BI tool
         does not have to compute DAX over millions of rows.
*/
CREATE OR REPLACE VIEW v_exec_dq_scorecard AS
WITH summary_metrics AS (
    SELECT 
        COUNT(*)::NUMERIC AS clean_cnt,
        (SELECT COUNT(*) FROM quarantined_kyc_records)::NUMERIC AS quarantine_cnt
    FROM verified_kyc_profiles
)
SELECT 
    clean_cnt AS verified_apps,
    quarantine_cnt AS flagged_apps,
    (clean_cnt + quarantine_cnt) AS total_processed,
    ROUND((clean_cnt / (clean_cnt + quarantine_cnt)) * 100, 2) AS data_health_pct
FROM summary_metrics;

/* View 2: Data Decay Time-Series
   Desc: Groups application volume and failure rates by day to build 
         a trend line for the dashboard.
*/
CREATE OR REPLACE VIEW v_dq_daily_trend AS
WITH daily_clean AS (
    SELECT 
        DATE(processed_at) AS metric_date, 
        COUNT(*) AS clean_cnt 
    FROM verified_kyc_profiles
    GROUP BY DATE(processed_at)
),
daily_flagged AS (
    SELECT 
        DATE(processed_at) AS metric_date, 
        COUNT(*) AS flagged_cnt 
    FROM quarantined_kyc_records
    GROUP BY DATE(processed_at)
)
SELECT 
    COALESCE(c.metric_date, f.metric_date) AS report_date,
    COALESCE(c.clean_cnt, 0) AS verified_volume,
    COALESCE(f.flagged_cnt, 0) AS quarantined_volume
FROM daily_clean c
FULL OUTER JOIN daily_flagged f 
    ON c.metric_date = f.metric_date
ORDER BY report_date DESC;

/* View 3: Failure Pareto Analysis
   Desc: Identifies the most common data entry errors to help the 
         engineering team fix frontend application bottlenecks.
*/
CREATE OR REPLACE VIEW v_dq_failure_pareto AS
SELECT 
    failure_reason,
    COUNT(*) AS failure_count,
    ROUND((COUNT(*) * 100.0) / SUM(COUNT(*)) OVER (), 2) AS percent_of_total_errors
FROM quarantined_kyc_records
GROUP BY failure_reason
ORDER BY failure_count DESC;

/* View 4: Financial Impact & Risk Exposure
   Desc: Translates data quality errors into business risk by showing 
         how much declared income is trapped in the quarantine zone.
*/
CREATE OR REPLACE VIEW v_dq_financial_exposure AS
SELECT 
    CASE 
        WHEN annual_inc < 50000 THEN 'Tier 3: < $50k'
        WHEN annual_inc BETWEEN 50000 AND 100000 THEN 'Tier 2: $50k - $100k'
        ELSE 'Tier 1: > $100k'
    END AS income_bracket,
    COUNT(*) AS trapped_applications,
    SUM(annual_inc) AS total_unverified_income
FROM quarantined_kyc_records
WHERE annual_inc > 0 -- Only counting positive incomes that failed other checks (like bad emails)
GROUP BY 1
ORDER BY income_bracket;