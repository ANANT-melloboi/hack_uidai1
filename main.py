#!/usr/bin/env python
"""
Aadhaar KAVACH 

This script runs the complete Aadhaar anomaly detection system:
1. Generates mock Aadhaar update data
2. Performs feature engineering
3. Applies anomaly detection using Isolation Forest
4. Calculates risk scores
5. Displays results
"""

import pandas as pd
import numpy as np
from datetime import datetime
import sys
import os

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import our modules
from data_generator import generate_mock_aadhaar_data
from feature_engineering import AadhaarFeatureEngineer
from anomaly_detection import AadhaarAnomalyDetector
from risk_scoring import AadhaarRiskAnalyzer


def main():
    print("="*70)
    print("🛡️  Aadhaar Integrity Shield - Proactive Anomaly Detection System")
    print("="*70)
    
    print("\n🚀 Starting system initialization...")
    
    # Step 1: Generate mock data
    print("\n📊 Generating mock Aadhaar update data...")
    df = generate_mock_aadhaar_data(n_records=5000)
    print(f"✅ Generated {len(df)} records successfully")
    
    # Display basic info about the data
    print(f"\n📋 Data Overview:")
    print(f"   - Total records: {len(df)}")
    print(f"   - Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
    print(f"   - Unique Aadhaar IDs: {df['aadhaar_id'].nunique()}")
    print(f"   - Unique centers: {df['center_id'].nunique()}")
    print(f"   - Unique PIN codes: {df['pin_code'].nunique()}")
    print(f"   - Update types: {list(df['update_type'].unique())}")
    
    # Step 2: Initialize the risk analyzer
    print("\n⚙️  Initializing risk analysis engine...")
    analyzer = AadhaarRiskAnalyzer()
    
    # Fit the detector to the data
    print("🔍 Fitting anomaly detection model...")
    analyzer.detector.fit(df)
    print("✅ Model fitted successfully")
    
    # Step 3: Perform complete analysis
    print("\n🔬 Performing comprehensive risk analysis...")
    df_analyzed = analyzer.analyze(df)
    print("✅ Analysis completed")
    
    # Step 4: Generate alerts
    print("\n🚨 Generating alerts...")
    alerts = analyzer.generate_alerts(df_analyzed)
    print(f"✅ Generated {len(alerts)} alerts")
    
    # Step 5: Display results
    print("\n📈 Analysis Results:")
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
    
    # Top high-risk entities
    print(f"\n⚠️  Top 5 High-Risk Aadhaar IDs:")
    high_risk_entities = analyzer.scorer.get_high_risk_entities(df_analyzed, top_n=5)
    for idx, row in high_risk_entities.iterrows():
        print(f"  - {row['aadhaar_id']}: Risk Score {row['risk_score']:.2f}, "
              f"Type: {row['update_type']}, Center: {row['center_id']}")
    
    # Sample alerts
    if alerts:
        print(f"\n🚨 Sample Alerts:")
        for i, alert in enumerate(alerts[:3]):  # Show first 3 alerts
            print(f"  {i+1}. {alert['aadhaar_id']} - Risk: {alert['risk_score']}, "
                  f"Center: {alert['center_id']}, Reason: {alert['reason']}")
    
    print(f"\n💾 Saving results to 'aadhaar_anomaly_analysis.csv'...")
    df_analyzed.to_csv('aadhaar_anomaly_analysis.csv', index=False)
    print("✅ Results saved successfully")
    
    print(f"\n🎉 System Integrity Shield analysis completed!")
    print(f"🔍 Dashboard available: Run 'streamlit run app.py' to view interactive dashboard")
    
    return df_analyzed, alerts


if __name__ == "__main__":
    df_results, alerts = main()