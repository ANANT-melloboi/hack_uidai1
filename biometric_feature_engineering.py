"""
Specialized Feature Engineering for Aadhaar Biometric Data
Extends the base feature engineering to handle biometric-specific patterns
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler
from feature_engineering import AadhaarFeatureEngineer


class AadhaarBiometricFeatureEngineer(AadhaarFeatureEngineer):
    """
    Extends the base AadhaarFeatureEngineer to handle biometric-specific features
    """
    
    def __init__(self):
        super().__init__()
        self.scaler = StandardScaler()
        
    def calculate_biometric_specific_features(self, df):
        """
        Calculate features specific to biometric data patterns
        """
        df = df.copy()
        
        # Check if biometric data columns exist
        if 'biometric_total' in df.columns:
            # Biometric volume features
            df['biometric_volume'] = df['biometric_total']
            
            # Calculate biometric volume per location over time
            location_biometric_stats = df.groupby(['pin_code', df['timestamp'].dt.date]).agg({
                'biometric_volume': ['sum', 'mean', 'std', 'count']
            }).fillna(0)
            
            # Flatten column names
            location_biometric_stats.columns = [
                f'loc_bio_{stat}_{agg}' 
                for agg, stat in location_biometric_stats.columns
            ]
            location_biometric_stats = location_biometric_stats.reset_index()
            
            # Merge back to main dataframe
            df = df.merge(location_biometric_stats, 
                         left_on=['pin_code', df['timestamp'].dt.date],
                         right_on=[location_biometric_stats.columns[0], location_biometric_stats.columns[1]], 
                         how='left')
        
        if 'bio_age_5_17' in df.columns and 'bio_age_17_' in df.columns:
            # Age-group specific features
            df['bio_ratio_young_to_adult'] = df['bio_age_5_17'] / (df['bio_age_17_'] + 1)  # +1 to avoid division by zero
            df['bio_age_group_diversity'] = (df['bio_age_5_17'] > 0).astype(int) + (df['bio_age_17_'] > 0).astype(int)
            df['bio_total_activity'] = df['bio_age_5_17'] + df['bio_age_17_']
            
            # Calculate age group ratios per location
            location_age_stats = df.groupby(['pin_code']).agg({
                'bio_ratio_young_to_adult': ['mean', 'std'],
                'bio_age_group_diversity': 'mean',
                'bio_total_activity': ['sum', 'mean']
            }).fillna(0)
            
            # Flatten column names
            location_age_stats.columns = [
                f'loc_age_{stat}_{agg}' 
                for agg, stat in location_age_stats.columns
            ]
            location_age_stats = location_age_stats.reset_index()
            
            # Merge back to main dataframe
            df = df.merge(location_age_stats, on='pin_code', how='left')
        
        # State and district specific features
        if 'state' in df.columns:
            state_activity = df.groupby('state').agg({
                'biometric_total' if 'biometric_total' in df.columns else 'total_updates': ['mean', 'sum', 'count']
            })
            state_activity.columns = [f'state_avg_activity', 'state_total_activity', 'state_update_count']
            state_activity = state_activity.reset_index()
            
            df = df.merge(state_activity, on='state', how='left')
        
        if 'district' in df.columns:
            district_activity = df.groupby('district').agg({
                'biometric_total' if 'biometric_total' in df.columns else 'total_updates': ['mean', 'sum', 'count']
            })
            district_activity.columns = [f'district_avg_activity', 'district_total_activity', 'district_update_count']
            district_activity = district_activity.reset_index()
            
            df = df.merge(district_activity, on='district', how='left')
        
        return df
    
    def engineer_features(self, df):
        """
        Override the base method to include biometric-specific features
        """
        # First, run the base feature engineering
        df, numerical_features = super().engineer_features(df)
        
        # Add biometric-specific features
        df = self.calculate_biometric_specific_features(df)
        
        # Add any new biometric-specific features to the feature list
        biometric_features = []
        for col in df.columns:
            if ('bio_' in col.lower() or 'biometric' in col.lower() or 
                'age' in col.lower() or 'volume' in col.lower() or
                'state_' in col.lower() or 'district_' in col.lower() or
                'loc_' in col.lower()):
                if col not in numerical_features and df[col].dtype in ['int64', 'float64']:
                    biometric_features.append(col)
        
        numerical_features.extend(biometric_features)
        
        # Handle missing values for new features
        for feature in biometric_features:
            if feature in df.columns:
                df[feature] = df[feature].fillna(df[feature].median())
        
        return df, numerical_features
    
    def prepare_features_for_modeling(self, df, numerical_features):
        """
        Prepare features for machine learning models, handling any new features
        """
        # Select only numerical features that exist in the dataframe
        available_features = [f for f in numerical_features if f in df.columns and df[f].dtype in ['int64', 'float64']]
        
        if not available_features:
            # If no numerical features available, create basic ones
            available_features = ['total_updates'] if 'total_updates' in df.columns else []
            if not available_features:
                # Create a basic feature if nothing exists
                df['basic_feature'] = 1
                available_features = ['basic_feature']
        
        X = df[available_features].copy()
        
        # Fill any remaining NaN values
        X = X.fillna(X.median())
        
        # Standardize features
        X_scaled = self.scaler.fit_transform(X)
        
        return X_scaled, X.columns.tolist()


def create_biometric_feature_engineer():
    """
    Factory function to create a biometric-aware feature engineer
    """
    return AadhaarBiometricFeatureEngineer()


# Example usage
if __name__ == "__main__":
    # This would be used with real data like:
    # from data_converter import load_and_convert_aadhaar_data
    # df_real = load_and_convert_aadhaar_data("api_data_aadhar_biometric")
    # 
    # engineer = AadhaarBiometricFeatureEngineer()
    # df_engineered, features = engineer.engineer_features(df_real)
    # print(f"Engineered {len(features)} features")
    # print(f"Features: {features[:10]}...")  # Show first 10 features
    
    print("AadhaarBiometricFeatureEngineer ready for use with real biometric data")