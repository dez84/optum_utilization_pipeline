import pandas as pd
import numpy as np

# 1. Generate Raw Provider Dimension Data
providers = pd.DataFrame({
    'provider_id': [f'PROV-{i:03d}' for i in range(1, 11)],
    'provider_name': [
        'Dr. Alice Smith ', 'Dr. Bob Jones', 'Dr. Charlie Brown', 'Dr. Diana Prince',
        'Dr. Evan Wright', 'Dr. Fiona Gallagher', 'Dr. George Costanza', 'Dr. Helen Hunt',
        'Dr. Ian Malcolm', 'Dr. Julia Roberts'
    ],
    'specialty': ['Cardiology', 'Family Medicine', 'Pediatrics', 'Cardiology', 'Internal Medicine', 
                  'Family Medicine', 'Neurology', 'Pediatrics', 'Neurology', 'Internal Medicine'],
    'network_status': ['In-Network', 'In-Network', 'Out-of-Network', 'In-Network', 'In-Network',
                      'Out-of-Network', 'In-Network', 'In-Network', 'Out-of-Network', 'In-Network']
})

# 2. Generate Raw Facility Dimension Data
facilities = pd.DataFrame({
    'facility_id': [f'FAC-{i:02d}' for i in range(1, 5)],
    'facility_name': ['Methodist Hospital', 'Fairview Medical Center', 'North Memorial Health', 'Abbott Northwestern'],
    'region_state': ['MN', 'MN', 'MN', 'MN']
})

# 3. Generate Raw Utilization Fact Data with Operational Anomalies
np.random.seed(42)
rows = 150

utilization = pd.DataFrame({
    'claim_id': [f'CLM-{i:06d}' for i in range(100001, 100001 + rows)],
    'provider_id': np.random.choice(providers['provider_id'], size=rows),
    'facility_id': np.random.choice(facilities['facility_id'], size=rows),
    'claim_volume': np.random.randint(10, 250, size=rows),
    'total_reimbursement': np.random.uniform(5000, 75000, size=rows).round(2),
    'avg_processing_days': np.random.randint(5, 45, size=rows)
})

# Inject explicit anomalies for the validation engine to catch and isolate
utilization.loc[12, 'total_reimbursement'] = -1500.00  # Negative money error
utilization.loc[45, 'avg_processing_days'] = 210        # Out-of-bounds SLA processing delay
utilization.loc[88, 'provider_id'] = 'PROV-999'         # Orphaned ID violation (Referential Integrity Check)

# Export raw data to simulate receiving raw vendor files
providers.to_csv('data/raw_providers.csv', index=False)
facilities.to_csv('data/raw_facilities.csv', index=False)
utilization.to_csv('data/raw_utilization.csv', index=False)

print("✅ Successfully generated raw operational datasets with sample anomalies in data/")