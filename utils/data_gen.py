import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

def generate_synthetic_data(num_records=5000):
    # Online Data
    student_ids = [f"STU{str(i).zfill(5)}" for i in range(1, num_records + 1)]
    names = [f"Student {i}" for i in range(1, num_records + 1)]
    ages = np.random.randint(18, 30, size=num_records)
    genders = [random.choice(['Male', 'Female', 'Other']) for _ in range(num_records)]
    departments = [random.choice(['Computer Science', 'Engineering', 'Business', 'Arts', 'Science']) for _ in range(num_records)]
    
    online_data = []
    for i in range(num_records):
        online_data.append({
            'student_id': student_ids[i],
            'name': names[i],
            'age': int(ages[i]),
            'gender': genders[i],
            'department': departments[i],
            'lms_login': (datetime.now() - timedelta(days=random.randint(0, 30))).strftime('%Y-%m-%d %H:%M:%S'),
            'assignment_status': random.choice(['Submitted', 'Pending', 'Late']),
            'ip_address': f"192.168.{random.randint(1, 254)}.{random.randint(1, 254)}",
            'device': random.choice(['Laptop', 'Mobile', 'Tablet', 'Desktop'])
        })
    
    # Offline Data
    offline_data = []
    for i in range(num_records):
        offline_data.append({
            'student_id': student_ids[i],
            'biometric_attendance': random.choice(['Present', 'Absent']),
            'library_usage': int(random.randint(0, 50)),
            'campus_movement': random.choice(['North Gate', 'South Gate', 'Library', 'Hostel', 'Academic Block']),
            'rfid_access': f"RFID-{random.randint(1000, 9999)}"
        })
        
    df_online = pd.DataFrame(online_data)
    df_offline = pd.DataFrame(offline_data)
    
    return df_online, df_offline

if __name__ == "__main__":
    df_on, df_off = generate_synthetic_data(100)
    print("Online Data Sample:")
    print(df_on.head())
    print("\nOffline Data Sample:")
    print(df_off.head())
