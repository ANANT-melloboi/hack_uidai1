import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_mock_aadhaar_data(n_records=10000):
    """
    Generate mock Aadhaar update data for anomaly detection
    """
    # Define possible update types
    update_types = ['Address', 'Mobile', 'Biometric', 'Demographic', 'Photo']
    # Define some realistic PIN codes for India
    pin_codes = [str(random.randint(100000, 999999)) for _ in range(100)]
    # Generate enrollment center IDs
    center_ids = [f"CENTER_{i}" for i in range(50)]
    
    data = []
    
    for i in range(n_records):
        # Generate random Aadhaar numbers (first 8 digits are usually public in examples)
        aadhaar_id = f"AADHAR_{random.randint(1000, 9999)}_{random.randint(1000, 9999)}_{random.randint(1000, 9999)}"
        
        # Random update type
        update_type = random.choice(update_types)
        
        # Random timestamp in the last year
        start_date = datetime.now() - timedelta(days=365)
        random_date = start_date + timedelta(days=random.randint(0, 365))
        
        # Random PIN code and center ID
        pin_code = random.choice(pin_codes)
        center_id = random.choice(center_ids)
        
        record = {
            'aadhaar_id': aadhaar_id,
            'update_type': update_type,
            'timestamp': random_date,
            'pin_code': pin_code,
            'center_id': center_id
        }
        data.append(record)
    
    # Introduce some anomalous patterns
    # Add repeated updates for some Aadhaar numbers (potential fraud)
    for _ in range(100):
        aadhaar_id = f"AADHAR_ANOMALY_{random.randint(1000, 9999)}_{random.randint(1000, 9999)}_{random.randint(1000, 9999)}"
        base_date = datetime.now() - timedelta(days=random.randint(1, 30))
        
        # Create 5-10 updates in a short period
        for j in range(random.randint(5, 10)):
            update_type = random.choice(update_types)
            pin_code = random.choice(pin_codes)
            center_id = random.choice(center_ids)
            
            record = {
                'aadhaar_id': aadhaar_id,
                'update_type': update_type,
                'timestamp': base_date + timedelta(hours=j*2),
                'pin_code': pin_code,
                'center_id': center_id
            }
            data.append(record)
    
    # Add some centers with unusually high activity
    for _ in range(50):
        center_id = "ANOMALY_CENTER_" + str(random.randint(1, 10))
        aadhaar_id = f"AADHAR_{random.randint(1000, 9999)}_{random.randint(1000, 9999)}_{random.randint(1000, 9999)}"
        update_type = random.choice(update_types)
        pin_code = random.choice(pin_codes)
        
        record = {
            'aadhaar_id': aadhaar_id,
            'update_type': update_type,
            'timestamp': datetime.now() - timedelta(minutes=random.randint(1, 1440)),
            'pin_code': pin_code,
            'center_id': center_id
        }
        data.append(record)
    
    df = pd.DataFrame(data)
    df = df.sort_values('timestamp').reset_index(drop=True)
    return df

if __name__ == "__main__":
    # Generate sample data
    df = generate_mock_aadhaar_data()
    print(f"Generated {len(df)} records")
    print("\nFirst 10 records:")
    print(df.head(10))
    print("\nData Info:")
    print(df.info())
    
    # Save to CSV
    df.to_csv('mock_aadhaar_updates.csv', index=False)
    print("\nData saved to 'mock_aadhaar_updates.csv'")