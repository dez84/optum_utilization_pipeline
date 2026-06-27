import pandas as pd
import duckdb
import os

def run_pipeline():
    print("⏳ Initiating Optum Utilization Data Pipeline...")
    
    # 1. Ingest Raw Datasets
    prov_df = pd.read_csv('data/raw_providers.csv')
    fac_df = pd.read_csv('data/raw_facilities.csv')
    util_df = pd.read_csv('data/raw_utilization.csv')
    
    # 2. Structural Normalization (Cleaning whitespace errors)
    prov_df['provider_name'] = prov_df['provider_name'].str.strip()
    
    # 3. Establish Quality Metrics & Defensive Guardrails
    valid_rows = []
    anomaly_rows = []
    
    valid_provider_ids = set(prov_df['provider_id'])
    
    for _, row in util_df.iterrows():
        reasons = []
        
        # Rule A: Financial Boundary Validation
        if row['total_reimbursement'] <= 0:
            reasons.append("Negative/Zero Reimbursement")
            
        # Rule B: Operational SLA Bounds Check
        if row['avg_processing_days'] > 180:
            reasons.append("SLA Exceeded > 180 Days")
            
        # Rule C: Relational Referential Integrity Check
        if row['provider_id'] not in valid_provider_ids:
            reasons.append("Orphaned Provider Reference")
            
        # Routing Logic based on evaluations
        row_dict = row.to_dict()
        if reasons:
            row_dict['quarantine_reasons'] = "; ".join(reasons)
            anomaly_rows.append(row_dict)
        else:
            valid_rows.append(row_dict)
            
    # Process Logs and Dataframes
    clean_util_df = pd.DataFrame(valid_rows)
    anomalies_df = pd.DataFrame(anomaly_rows)
    
    # Export Anomaly Logs to CSV
    anomalies_df.to_csv('data/quarantined_claims_log.csv', index=False)
    
    # 4. Write Normalized Structure out to local Relational Warehouse Instance
    db_file = 'optum_analytics.db'
    if os.path.exists(db_file):
        os.remove(db_file) # Refresh DB instance locally
        
    conn = duckdb.connect(db_file)
    
    # Load Dimensions and Fact Table
    conn.execute("CREATE TABLE provider_dim AS SELECT * FROM prov_df")
    conn.execute("CREATE TABLE facility_dim AS SELECT * FROM fac_df")
    conn.execute("CREATE TABLE utilization_fact AS SELECT * FROM clean_util_df")
    
    # Output Logging to Console
    total_inbound = len(util_df)
    total_clean = len(clean_util_df)
    total_dirty = len(anomalies_df)
    dq_score = (total_clean / total_inbound) * 100
    
    print("\n--- PIPELINE METRICS RECONCILIATION ---")
    print(f"📥 Total Inbound Transactions: {total_inbound}")
    print(f"✅ Successfully Validated & Normalized: {total_clean}")
    print(f"⚠️ Quarantined Anomalies Isolated: {total_dirty}")
    print(f"📊 Evaluated Inbound Data Quality: {dq_score:.1f}%")
    print("----------------------------------------\n")
    conn.close()

if __name__ == "__main__":
    run_pipeline()