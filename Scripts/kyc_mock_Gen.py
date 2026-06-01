import os
import pandas as pd
import numpy as np


# Function to generate data

def build_messy_kyc_dataset():
    print("Initializing generation of 500,000 KYC profiles...")
    np.random.seed(42)
    total_records = 500000
    
    # 1. Base Identifiers
    kyc_ids = [f"APP-{np.random.randint(1000000, 9999999)}" for _ in range(total_records)]
    names = [f"Customer_{i}" for i in range(total_records)]
    
    # 2. PII Data Generation
    emails = [f"user{i}@example.com" for i in range(total_records)]
    phones = [f"9{np.random.randint(100000000, 999999999)}" for _ in range(total_records)]
    incomes = np.round(np.random.uniform(25000.00, 150000.00, total_records), 2)
    
    df = pd.DataFrame({
        'application_id': kyc_ids,
        'customer_name': names,
        'email_address': emails,
        'phone_number': phones,
        'annual_income': incomes
    })
    
    # 3. Injecting Data Quality Anomalies 
    print("Injecting compliance anomalies (Negative income, Bad Emails, Bad Phones)...")
    
    # Anomaly 1: Negative/Zero Income (Impossible for credit risk models)
    neg_indices = np.random.choice(total_records, size=3000, replace=False)
    df.loc[neg_indices, 'annual_income'] = -500.00
    
    # Anomaly 2: Bad Email Formats (Missing '@')
    email_indices = np.random.choice(total_records, size=1500, replace=False)
    df.loc[email_indices, 'email_address'] = "invalid_email_format.com"
    
    # Anomaly 3: Phone numbers too short
    phone_indices = np.random.choice(total_records, size=2000, replace=False)
    df.loc[phone_indices, 'phone_number'] = "999" 
    
    # Save locally
    os.makedirs('../data', exist_ok=True)
    df.to_csv('../data/raw_messy_kyc.csv', index=False)
    print("Success: Generated raw_messy_kyc.csv")

# To save from automatic usage by mistake
# only runs when this specific file called
if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    build_messy_kyc_dataset()