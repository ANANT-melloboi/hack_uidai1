"""
Data Adapter for Real Aadhaar Biometric Data
Converts real Aadhaar biometric data to the format expected by our anomaly detection system
"""

import pandas as pd
import numpy as np
from datetime import datetime
import glob
import os
from typing import List, Tuple, Optional


class AadhaarDataConverter:
    """
    Converts real Aadhaar biometric data to the format compatible with our anomaly detection system
    """
    
    def __init__(self):
        # Mapping of real data columns to our system format
        self.column_mapping = {
            'date': 'timestamp',
            'state': 'state',  # Will be kept for additional context
            'district': 'district',  # Will be kept for additional context
            'pincode': 'pin_code',  # Rename to match our system
            'bio_age_5_17': 'biometric_count_age_5_17',  # Rename for clarity
            'bio_age_17_': 'biometric_count_age_17_plus'  # Rename for clarity
        }
    
    def load_real_data(self, data_directory: str) -> pd.DataFrame:
        """
        Load all CSV files from the given directory and combine them
        """
        csv_files = glob.glob(os.path.join(data_directory, "*.csv"))
        
        if not csv_files:
            raise FileNotFoundError(f"No CSV files found in directory: {data_directory}")
        
        print(f"Found {len(csv_files)} CSV files to process...")
        
        # Read and concatenate all files
        dfs = []
        for i, file in enumerate(csv_files):
            print(f"Loading file {i+1}/{len(csv_files)}: {os.path.basename(file)}")
            df_chunk = pd.read_csv(file)
            dfs.append(df_chunk)
        
        # Combine all dataframes
        combined_df = pd.concat(dfs, ignore_index=True)
        print(f"Combined dataset shape: {combined_df.shape}")
        
        return combined_df
    
    def convert_to_system_format(self, real_data: pd.DataFrame) -> pd.DataFrame:
        """
        Convert real Aadhaar biometric data to our system format
        """
        print("Converting real data to system format...")
        
        # Make a copy to avoid modifying the original
        df = real_data.copy()
        
        # Convert date column to datetime
        df['timestamp'] = pd.to_datetime(df['date'], format='%d-%m-%Y', errors='coerce')
        
        # Handle missing timestamps
        original_count = len(df)
        df = df.dropna(subset=['timestamp'])
        print(f"Dropped {original_count - len(df)} rows with invalid dates")
        
        # Create synthetic Aadhaar IDs since real data doesn't contain them
        # We'll create pseudo-Aadhaar IDs based on location and time patterns
        df['aadhaar_id'] = self._generate_synthetic_aadhaar_ids(df)
        
        # Map the columns to our system format
        df['pin_code'] = df['pincode'].astype(str)
        
        # Create center_id based on district and state combination
        df['center_id'] = df['state'].str[:3].str.upper() + '_' + df['district'].str[:3].str.upper()
        
        # Create update_type based on the biometric activity
        df['update_type'] = self._determine_update_type(df)
        
        # Create total biometric count as a measure of activity
        df['biometric_total'] = df['bio_age_5_17'] + df['bio_age_17_']
        
        # Select and reorder columns to match our system format
        system_format_columns = [
            'aadhaar_id', 'update_type', 'timestamp', 'pin_code', 'center_id'
        ]
        
        # Add any additional columns that might be useful
        for col in ['state', 'district', 'biometric_total', 'bio_age_5_17', 'bio_age_17_']:
            if col in df.columns:
                system_format_columns.append(col)
        
        # Ensure all required columns exist
        for col in ['aadhaar_id', 'update_type', 'timestamp', 'pin_code', 'center_id']:
            if col not in df.columns:
                print(f"Warning: Column '{col}' not found in converted data")
        
        # Select only the columns that exist in the dataframe
        existing_columns = [col for col in system_format_columns if col in df.columns]
        result_df = df[existing_columns].copy()
        
        print(f"Converted data shape: {result_df.shape}")
        
        return result_df
    
    def _generate_synthetic_aadhaar_ids(self, df: pd.DataFrame) -> pd.Series:
        """
        Generate synthetic Aadhaar IDs based on location and time patterns
        This simulates multiple updates from the same location at similar times
        """
        # Create groups based on location and date
        df_temp = df.copy()
        df_temp['date_str'] = df_temp['timestamp'].dt.strftime('%Y%m%d')
        df_temp['location_group'] = df_temp['state'] + '_' + df_temp['district'].astype(str) + '_' + df_temp['date_str']
        
        # Create a mapping from location groups to synthetic Aadhaar IDs
        unique_groups = df_temp['location_group'].unique()
        group_to_aadhaar = {}
        
        for i, group in enumerate(unique_groups):
            # Generate a synthetic Aadhaar ID for this group
            synthetic_id = f"SAAHAR_{group.replace(' ', '_').replace('-', '_')}_{i:06d}"
            group_to_aadhaar[group] = synthetic_id
        
        # Map each row to its corresponding synthetic Aadhaar ID
        aadhaar_ids = df_temp['location_group'].map(group_to_aadhaar)
        
        # To simulate multiple people in the same location, add variation based on biometric counts
        df_temp['aadhaar_id_base'] = aadhaar_ids
        df_temp['variation'] = (df_temp['bio_age_5_17'] + df_temp['bio_age_17_']) % 100
        
        # Create final Aadhaar IDs with variation
        final_ids = df_temp['aadhaar_id_base'] + '_' + df_temp['variation'].astype(str)
        
        return final_ids
    
    def _determine_update_type(self, df: pd.DataFrame) -> pd.Series:
        """
        Determine update type based on the biometric activity patterns
        """
        # Create update types based on the biometric activity composition
        conditions = [
            (df['bio_age_5_17'] > df['bio_age_17_']) & (df['bio_age_5_17'] > 0),
            (df['bio_age_17_'] > df['bio_age_5_17']) & (df['bio_age_17_'] > 0),
            (df['bio_age_5_17'] == df['bio_age_17_']) & (df['bio_age_5_17'] > 0),
            (df['bio_age_5_17'] == 0) & (df['bio_age_17_'] == 0)
        ]
        
        choices = ['Biometric_Youth', 'Biometric_Adult', 'Biometric_Mixed', 'Biometric_Check']
        update_types = np.select(conditions, choices, default='Biometric_General')
        
        return pd.Series(update_types, index=df.index)
    
    def process_data_directory(self, data_directory: str) -> pd.DataFrame:
        """
        Complete process: Load real data and convert to system format
        """
        # Load the real data
        real_data = self.load_real_data(data_directory)
        
        # Convert to system format
        system_data = self.convert_to_system_format(real_data)
        
        return system_data


def load_and_convert_aadhaar_data(data_directory: str) -> pd.DataFrame:
    """
    Convenience function to load and convert Aadhaar biometric data
    """
    converter = AadhaarDataConverter()
    return converter.process_data_directory(data_directory)


# Example usage and testing
if __name__ == "__main__":
    # Example usage (commented out to avoid errors if directory doesn't exist)
    """
    try:
        # Convert the real data
        real_data_path = "api_data_aadhar_biometric"
        converted_data = load_and_convert_aadhaar_data(real_data_path)
        
        print("Converted data sample:")
        print(converted_data.head(10))
        print(f"\nConverted data shape: {converted_data.shape}")
        print(f"Columns: {list(converted_data.columns)}")
        
        # Basic statistics
        print(f"\nDate range: {converted_data['timestamp'].min()} to {converted_data['timestamp'].max()}")
        print(f"Unique locations (pin codes): {converted_data['pin_code'].nunique()}")
        print(f"Unique centers: {converted_data['center_id'].nunique()}")
        print(f"Update types: {converted_data['update_type'].unique()}")
        
        # Save converted data
        converted_data.to_csv('converted_aadhaar_data.csv', index=False)
        print("\nConverted data saved to 'converted_aadhaar_data.csv'")
        
    except Exception as e:
        print(f"Error processing data: {e}")
    """
    pass