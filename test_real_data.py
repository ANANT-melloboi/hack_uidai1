#!/usr/bin/env python
"""
Test Script: Aadhaar Integrity Shield with Real Biometric Data

This script tests the complete system using real Aadhaar biometric data
"""

import pandas as pd
import numpy as np
import sys
import os

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import our modules
from data_converter import load_and_convert_aadhaar_data
from biometric_feature_engineering import AadhaarBiometricFeatureEngineer
from anomaly_detection import AadhaarAnomalyDetector
from risk_scoring import AadhaarRiskAnalyzer


def test_with_real_data():
    print("="*70)
    print("🧪 Testing Aadhaar Integrity Shield with Real Biometric Data")
    print("="*70)
    
    try:
        # Step 1: Load and convert real Aadhaar biometric data
        print("\n📊 Loading real Aadhaar biometric data...")
        data_dir = "api_data_aadhar_biometric"
        
        if not os.path.exists(data_dir):
            print(f"❌ Directory {data_dir} not found!")
            print("Please ensure the real Aadhaar biometric data is in the correct directory.")
            return None, None
        
        df_real = load_and_convert_aadhaar_data(data_dir)
        print(f"✅ Loaded {len(df_real)} records from real biometric data")
        
        # Display basic info about the converted data
        print(f"\n📋 Converted Data Overview:")
        print(f"   - Total records: {len(df_real)}")
        print(f"   - Date range: {df_real['timestamp'].min()} to {df_real['timestamp'].max()}")
        print(f"   - Unique locations (pin codes): {df_real['pin_code'].nunique()}")
        print(f"   - Unique centers: {df_real['center_id'].nunique()}")
        print(f"   - States: {df_real['state'].nunique() if 'state' in df_real.columns else 0}")
        print(f"   - Districts: {df_real['district'].nunique() if 'district' in df_real.columns else 0}")
        print(f"   - Update types: {list(df_real['update_type'].unique()) if 'update_type' in df_real.columns else []}")
        
        # Step 2: Initialize the risk analyzer with biometric-aware feature engineering
        print("\n⚙️  Initializing biometric-aware risk analysis engine...")
        analyzer = AadhaarRiskAnalyzer()
        
        # Replace the default feature engineer with the biometric-aware one
        from biometric_feature_engineering import create_biometric_feature_engineer
        analyzer.detector.feature_engineer = create_biometric_feature_engineer()
        
        # Step 3: Fit the detector to the real data
        print("🔍 Fitting anomaly detection model to real data...")
        analyzer.detector.fit(df_real)
        print("✅ Model fitted successfully")
        
        # Step 4: Perform complete analysis
        print("\n🔬 Performing comprehensive risk analysis on real data...")
        df_analyzed = analyzer.analyze(df_real)
        print("✅ Analysis completed")
        
        # Step 5: Generate alerts
        print("\n🚨 Generating alerts from real data...")
        alerts = analyzer.generate_alerts(df_analyzed)
        print(f"✅ Generated {len(alerts)} alerts from real data")
        
        # Step 6: Display results
        print("\n📈 Analysis Results from Real Data:")
        print("-" * 50)
        
        # Risk summary
        risk_summary = analyzer.scorer.get_risk_summary(df_analyzed)
        print(f"Total Records: {risk_summary['total_records']}")
        print(f"Normal Cases: {risk_summary['normal_count']} ({risk_summary['normal_pct']}%)")
        print(f"Monitor Cases: {risk_summary['monitor_count']} ({risk_summary['monitor_pct']}%)")
        print(f"Flag for Review: {risk_summary['flag_count']} ({risk_summary['flag_pct']}%)")
        print(f"Average Risk Score: {risk_summary['avg_risk_score']:.2f}")
        
        # Anomaly summary
        anomaly_summary = analyzer.detector.get_anomaly_summary(df_analyzed)
        print(f"\nAnomaly Detection:")
        print(f"  - Total Anomalies: {anomaly_summary['anomaly_count']} ({anomaly_summary['anomaly_percentage']}%)")
        
        # Top suspicious centers
        print(f"\n🏢 Top 5 Suspicious Centers by Risk Score:")
        suspicious_centers = analyzer.scorer.get_suspicious_centers(df_analyzed, top_n=5)
        for center, stats in suspicious_centers.iterrows():
            print(f"  - {center}: Avg Risk {stats['avg_risk_score']:.2f}, "
                  f"Max Risk {stats['max_risk_score']:.2f}, {stats['update_count']} updates")
        
        # Top suspicious regions
        print(f"\n🌍 Top 5 Suspicious Regions by Risk Score:")
        suspicious_regions = analyzer.scorer.get_suspicious_regions(df_analyzed, top_n=5)
        for region, stats in suspicious_regions.iterrows():
            print(f"  - {region}: Avg Risk {stats['avg_risk_score']:.2f}, "
                  f"Max Risk {stats['max_risk_score']:.2f}, {stats['update_count']} updates")
        
        # Sample alerts
        if alerts:
            print(f"\n🚨 Sample Alerts from Real Data:")
            for i, alert in enumerate(alerts[:5]):  # Show first 5 alerts
                print(f"  {i+1}. {alert['aadhaar_id']} - Risk: {alert['risk_score']:.2f}, "
                      f"Center: {alert['center_id']}, Type: {alert['update_type']}")
        else:
            print(f"\n✅ No high-risk alerts generated from real data")
        
        print(f"\n💾 Saving real data analysis results to 'real_aadhaar_analysis.csv'...")
        df_analyzed.to_csv('real_aadhaar_analysis.csv', index=False)
        print("✅ Real data analysis results saved successfully")
        
        print(f"\n🎉 Real Aadhaar biometric data analysis completed!")
        print(f"📊 System is successfully processing real-world data patterns")
        
        return df_analyzed, alerts
        
    except Exception as e:
        print(f"\n❌ Error during real data analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        return None, None


def test_with_sample_real_data():
    """
    Test with a small sample of real data to demonstrate the process
    """
    print("\n🧪 Testing with a sample of real data...")
    
    try:
        # Load a small sample of the real data
        data_file = "api_data_aadhar_biometric/api_data_aadhar_biometric_0_500000.csv"
        
        if os.path.exists(data_file):
            # Load a sample of the real data
            df_sample = pd.read_csv(data_file, nrows=1000)  # Using only first 1000 rows for testing
            print(f"✅ Loaded sample of {len(df_sample)} records from real data")
            
            # Convert the sample data
            from data_converter import AadhaarDataConverter
            converter = AadhaarDataConverter()
            df_converted = converter.convert_to_system_format(df_sample)
            
            print(f"✅ Converted sample data to system format: {df_converted.shape}")
            
            # Display sample
            print("\n📋 Sample of converted real data:")
            print(df_converted.head())
            
            # Test feature engineering
            print("\n⚙️  Testing biometric feature engineering...")
            engineer = AadhaarBiometricFeatureEngineer()
            df_engineered, features = engineer.engineer_features(df_converted)
            print(f"✅ Engineered {len(features)} features from real data")
            
            # Show some of the engineered features
            print(f"Sample features: {features[:10] if len(features) > 10 else features}")
            
            return df_engineered, features
            
        else:
            print(f"❌ Real data file not found: {data_file}")
            print("Using mock data for demonstration...")
            return None, None
            
    except Exception as e:
        print(f"❌ Error in sample test: {str(e)}")
        import traceback
        traceback.print_exc()
        return None, None


def main():
    print("Testing Aadhaar Integrity Shield with Real Data Integration")
    
    # First, test with a sample of real data
    sample_result, sample_features = test_with_sample_real_data()
    
    if sample_result is not None:
        # If sample works, try full real data test
        df_results, alerts = test_with_real_data()
    else:
        print("\n⚠️  Real data not available, demonstrating with mock data enhanced for biometric patterns...")
        # Fall back to enhanced mock data that simulates biometric patterns
        from data_generator import generate_mock_aadhaar_data
        df = generate_mock_aadhaar_data(n_records=3000)
        
        # Add biometric-like columns to simulate real data
        df['biometric_total'] = np.random.poisson(5, size=len(df))  # Simulate biometric validation counts
        df['bio_age_5_17'] = np.random.poisson(2, size=len(df))   # Simulate young age group
        df['bio_age_17_'] = np.random.poisson(3, size=len(df))    # Simulate adult age group
        
        print("✅ Created enhanced mock data with biometric-like patterns")
        
        # Test with enhanced mock data
        analyzer = AadhaarRiskAnalyzer()
        from biometric_feature_engineering import create_biometric_feature_engineer
        analyzer.detector.feature_engineer = create_biometric_feature_engineer()
        
        analyzer.detector.fit(df)
        df_analyzed = analyzer.analyze(df)
        alerts = analyzer.generate_alerts(df_analyzed)
        
        print(f"\n📈 Analysis Results (Enhanced Mock Data):")
        risk_summary = analyzer.scorer.get_risk_summary(df_analyzed)
        print(f"Total Records: {risk_summary['total_records']}")
        print(f"Normal Cases: {risk_summary['normal_count']} ({risk_summary['normal_pct']}%)")
        print(f"Monitor Cases: {risk_summary['monitor_count']} ({risk_summary['monitor_pct']}%)")
        print(f"Flag for Review: {risk_summary['flag_count']} ({risk_summary['flag_pct']}%)")
        print(f"Average Risk Score: {risk_summary['avg_risk_score']:.2f}")
        
        df_analyzed.to_csv('enhanced_mock_analysis.csv', index=False)
        print("✅ Enhanced mock data analysis saved to 'enhanced_mock_analysis.csv'")
        
        return df_analyzed, alerts
    
    return sample_result, sample_features


if __name__ == "__main__":
    results = main()
    print("\n✅ Testing completed!")