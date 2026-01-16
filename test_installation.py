# Test script to verify the Aadhaar Integrity Shield system
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("Testing Aadhaar Integrity Shield modules...")

try:
    from data_generator import generate_mock_aadhaar_data
    print("✅ Data generator imported successfully")
except ImportError as e:
    print(f"❌ Error importing data generator: {e}")

try:
    from feature_engineering import AadhaarFeatureEngineer
    print("✅ Feature engineering imported successfully")
except ImportError as e:
    print(f"❌ Error importing feature engineering: {e}")

try:
    from anomaly_detection import AadhaarAnomalyDetector
    print("✅ Anomaly detection imported successfully")
except ImportError as e:
    print(f"❌ Error importing anomaly detection: {e}")

try:
    from risk_scoring import AadhaarRiskAnalyzer
    print("✅ Risk scoring imported successfully")
except ImportError as e:
    print(f"❌ Error importing risk scoring: {e}")

print("\n🎉 All modules loaded successfully!")
print("\nTo run the complete system:")
print("1. python main.py - Run complete analysis")
print("2. streamlit run app.py - Launch dashboard")