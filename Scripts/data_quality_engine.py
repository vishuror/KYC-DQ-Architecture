import os
import pandas as pd
import re
from sqlalchemy import create_engine

# Note: Ensure PostgreSQL is installed locally and credentials match.
DB_CONN_STR = "postgresql://postgres:password@localhost:5432/dqengine"

def execute_dq_pipeline():
    engine = create_engine(DB_CONN_STR)
    
    print("Reading messy KYC data into memory...")
    df = pd.read_csv('../data/raw_messy_kyc.csv')
    
    # --- DATA QUALITY STANDARDIZATION & VECTORIZATION ---
    print("Executing Vectorized Data Quality Checks...")
    
    # 1. Regex check for valid email structure
    email_regex = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    valid_email = df['email_address'].astype(str).apply(lambda x: bool(re.match(email_regex, x)))
    
    # 2. Mathematical check for valid income
    valid_income = df['annual_income'] > 0
    
    # 3. String length check for valid phone (10 digits)
    valid_phone = df['phone_number'].astype(str).str.len() == 10
    
    # --- QUARANTINE ROUTING ---
    # Create a composite boolean mask where ALL conditions must be True
    clean_mask = valid_email & valid_income & valid_phone
    
    df_clean = df[clean_mask].copy()
    df_quarantine = df[~clean_mask].copy()
    
    # Append Metadata for Audit Lineage
    timestamp = pd.Timestamp.utcnow()
    df_clean['processed_at'] = timestamp
    df_quarantine['processed_at'] = timestamp
    
    # Tag exactly why the record failed for the Power BI Dashboard
    df_quarantine['failure_reason'] = "MULTIPLE_ERRORS"
    df_quarantine.loc[~valid_email, 'failure_reason'] = "INVALID_EMAIL"
    df_quarantine.loc[~valid_income, 'failure_reason'] = "NEGATIVE_OR_ZERO_INCOME"
    df_quarantine.loc[~valid_phone, 'failure_reason'] = "INVALID_PHONE_LENGTH"
    
    print(f"Data Quality Check Complete. Clean: {len(df_clean)} | Quarantined: {len(df_quarantine)}")
    
    # --- DATABASE INGESTION ---
    print("Streaming to PostgreSQL database...")
    try:
        # Pushing to the schemas we built in our SQL file
        df_clean.to_sql('verified_kyc_profiles', con=engine, if_exists='append', index=False)
        df_quarantine.to_sql('quarantined_kyc_records', con=engine, if_exists='append', index=False)
        print("Success: Pipeline execution finished.")
    except Exception as e:
        print(f"Database Ingestion Failed: {str(e)}")


# To save from automatic usage by mistake
# only runs when this specific file called
if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    execute_dq_pipeline()