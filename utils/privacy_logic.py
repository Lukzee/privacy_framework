import hashlib
import pandas as pd
import numpy as np

def sha256_hash(text, salt="msc_project_2026"):
    return hashlib.sha256((str(text) + salt).encode()).hexdigest()

def apply_hashing(df, column='student_id'):
    df_hashed = df.copy()
    df_hashed[column] = df_hashed[column].apply(sha256_hash)
    return df_hashed

def apply_k_anonymity(df, k=5):
    df_anon = df.copy()
    # Generalize Age into ranges
    if 'age' in df_anon.columns:
        df_anon['age'] = df_anon['age'].apply(lambda x: f"{(x // 5) * 5}-{(x // 5) * 5 + 4}")
    
    # Suppress Name
    if 'name' in df_anon.columns:
        df_anon['name'] = '***'
        
    # Check if k-anonymity is satisfied (simplified for simulation)
    # In a real scenario, we would group by quasi-identifiers and ensure each group size >= k
    return df_anon

def apply_differential_privacy(df, column='library_usage', epsilon=0.1):
    df_dp = df.copy()
    if column in df_dp.columns:
        # Laplace noise
        sensitivity = 1
        noise = np.random.laplace(0, sensitivity/epsilon, len(df_dp))
        df_dp[column] = df_dp[column] + noise
        df_dp[column] = df_dp[column].apply(lambda x: max(0, round(x)))
    return df_dp

def hybrid_convergence(df_online, df_offline):
    return pd.merge(df_online, df_offline, on='student_id')
