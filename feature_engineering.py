import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler


class AadhaarFeatureEngineer:
    def __init__(self):
        self.scaler = StandardScaler()
        
    def load_and_preprocess_data(self, csv_path):
        """Load and preprocess the Aadhaar update data"""
        df = pd.read_csv(csv_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    
    def calculate_update_frequency_features(self, df):
        """Calculate various frequency-based features"""
        # Count updates per Aadhaar in different time windows
        df_sorted = df.sort_values(['aadhaar_id', 'timestamp'])
        
        # Ensure timestamp column is datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Updates per Aadhaar per day
        df['date_only'] = df['timestamp'].dt.date
        df_day_counts = df.groupby(['aadhaar_id', 'date_only']).size().reset_index(name='updates_per_day')
        
        # Updates per Aadhaar per month
        df['month_only'] = df['timestamp'].dt.to_period('M')
        df_month_counts = df.groupby(['aadhaar_id', 'month_only']).size().reset_index(name='updates_per_month')
        
        # Merge back to main dataframe
        df = df.merge(df_day_counts, on=['aadhaar_id', 'date_only'], how='left')
        df = df.merge(df_month_counts, on=['aadhaar_id', 'month_only'], how='left')
        
        # Calculate time since last update for each Aadhaar
        df['time_since_last_update'] = df.groupby('aadhaar_id')['timestamp'].diff().dt.total_seconds() / 3600  # hours
        
        # Average time between updates per Aadhaar
        avg_time_between = df.groupby('aadhaar_id')['time_since_last_update'].mean().reset_index()
        avg_time_between.columns = ['aadhaar_id', 'avg_time_between_updates']
        df = df.merge(avg_time_between, on='aadhaar_id', how='left')
        
        # Clean up temporary columns
        df = df.drop(columns=['date_only', 'month_only'], errors='ignore')
        
        return df
    
    def calculate_center_features(self, df):
        """Calculate features related to enrollment centers"""
        # Updates per center per day
        df['date_only'] = df['timestamp'].dt.date
        center_daily_counts = df.groupby(['center_id', 'date_only']).size().reset_index(name='center_daily_updates')
        
        df = df.merge(center_daily_counts, 
                     on=['center_id', 'date_only'],
                     how='left')
        
        # Average updates per center
        center_avg = df.groupby('center_id')['center_daily_updates'].mean().reset_index()
        center_avg.columns = ['center_id', 'center_avg_daily_updates']
        df = df.merge(center_avg, on='center_id', how='left')
        
        # Center activity score (deviation from average)
        df['center_activity_score'] = df['center_daily_updates'] / (df['center_avg_daily_updates'] + 1e-8)
        
        return df
    
    def calculate_regional_features(self, df):
        """Calculate regional/pin code features"""
        # Updates per pin code per day
        df['date_only'] = df['timestamp'].dt.date
        pin_daily_counts = df.groupby(['pin_code', 'date_only']).size().reset_index(name='pin_daily_updates')
        
        df = df.merge(pin_daily_counts, 
                     on=['pin_code', 'date_only'],
                     how='left')
        
        # Average updates per pin code
        pin_avg = df.groupby('pin_code')['pin_daily_updates'].mean().reset_index()
        pin_avg.columns = ['pin_code', 'pin_avg_daily_updates']
        df = df.merge(pin_avg, on='pin_code', how='left')
        
        # Regional activity score
        df['regional_activity_score'] = df['pin_daily_updates'] / (df['pin_avg_daily_updates'] + 1e-8)
        
        return df
    
    def calculate_update_type_features(self, df):
        """Calculate features based on update type patterns"""
        # Count of each update type per Aadhaar
        update_type_counts = df.groupby(['aadhaar_id', 'update_type']).size().unstack(fill_value=0)
        update_type_counts.columns = [f'count_{col.lower()}_updates' for col in update_type_counts.columns]
        update_type_counts = update_type_counts.reset_index()
        
        df = df.merge(update_type_counts, on='aadhaar_id', how='left')
        
        # Handle case where real data might have different update types
        expected_cols = ['count_address_updates', 'count_mobile_updates', 
                        'count_biometric_updates', 'count_demographic_updates', 
                        'count_photo_updates']
        
        # Only sum columns that exist in the dataframe
        existing_cols = [col for col in expected_cols if col in df.columns]
        if existing_cols:
            df['total_updates'] = df[existing_cols].sum(axis=1)
        else:
            # For real Aadhaar biometric data, we might have different column names
            biometric_cols = [col for col in df.columns if 'biometric' in col.lower()]
            if biometric_cols:
                df['total_updates'] = df[biometric_cols].sum(axis=1)
            else:
                df['total_updates'] = 1  # Default to 1 if no specific counts found
        
        return df
    
    def engineer_features(self, df):
        """Main feature engineering pipeline"""
        # Ensure timestamp column is datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
            
        # Calculate various features
        df = self.calculate_update_frequency_features(df)
        df = self.calculate_center_features(df)
        df = self.calculate_regional_features(df)
        df = self.calculate_update_type_features(df)
            
        # Drop temporary date columns
        df = df.drop(columns=['date_only'], errors='ignore')
            
        # Create baseline comparison features
        overall_avg_updates = df['updates_per_day'].mean()
        df['updates_vs_baseline'] = df['updates_per_day'] / (overall_avg_updates + 1e-8)
            
        # Create time-based cyclical features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['month'] = df['timestamp'].dt.month
            
        # Cyclical encoding for time features
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
            
        # Select numerical features for anomaly detection
        numerical_features = [
            'updates_per_day', 'updates_per_month', 'time_since_last_update',
            'avg_time_between_updates', 'center_daily_updates', 'center_activity_score',
            'pin_daily_updates', 'regional_activity_score', 'total_updates',
            'updates_vs_baseline', 'hour_sin', 'hour_cos', 'day_sin', 'day_cos',
            'month_sin', 'month_cos'
        ]
            
        # Add update type counts
        for col in df.columns:
            if col.startswith('count_') and col.endswith('_updates'):
                numerical_features.append(col)
            
        # Handle missing values
        for feature in numerical_features:
            if feature in df.columns:
                df[feature] = df[feature].fillna(df[feature].median())
            
        return df, numerical_features
    
    def prepare_features_for_modeling(self, df, numerical_features):
        """Prepare features for machine learning models"""
        # Select only numerical features that exist in the dataframe
        available_features = [f for f in numerical_features if f in df.columns]
        
        X = df[available_features].copy()
        
        # Standardize features
        X_scaled = self.scaler.fit_transform(X)
        
        return X_scaled, X.columns.tolist()


# Example usage
if __name__ == "__main__":
    # Load data
    engineer = AadhaarFeatureEngineer()
    
    # Since we don't have the CSV file yet, we'll create a small example
    # In practice, you would load from the generated CSV
    sample_data = {
        'aadhaar_id': ['AADHAR_1234_5678_9012'] * 5,
        'update_type': ['Mobile', 'Address', 'Mobile', 'Biometric', 'Address'],
        'timestamp': pd.to_datetime([
            '2023-01-01 10:00:00', '2023-01-01 11:00:00', 
            '2023-01-02 09:00:00', '2023-01-03 14:00:00', 
            '2023-01-03 15:00:00'
        ]),
        'pin_code': ['110001'] * 5,
        'center_id': ['CENTER_1'] * 5
    }
    df_sample = pd.DataFrame(sample_data)
    
    # Engineer features
    df_engineered, features = engineer.engineer_features(df_sample)
    print("Features created:", features)
    print("\nSample of engineered data:")
    print(df_engineered.head())