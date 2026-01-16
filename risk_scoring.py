import pandas as pd
import numpy as np
from anomaly_detection import AadhaarAnomalyDetector
from feature_engineering import AadhaarFeatureEngineer


class AadhaarRiskScorer:
    def __init__(self):
        self.risk_weights = {
            'anomaly_score': 0.3,           # From isolation forest
            'update_frequency_risk': 0.25,  # High update frequency
            'time_interval_risk': 0.15,     # Short intervals between updates
            'center_activity_risk': 0.15,   # Suspicious center activity
            'regional_deviation_risk': 0.15 # Deviation from regional patterns
        }
        
    def calculate_update_frequency_risk(self, df):
        """Calculate risk based on update frequency"""
        # Higher risk for higher update frequency
        max_freq = df['updates_per_day'].max()
        if max_freq > 0:
            df['update_frequency_risk'] = (df['updates_per_day'] / max_freq) * 100
        else:
            df['update_frequency_risk'] = 0
            
        return df
    
    def calculate_time_interval_risk(self, df):
        """Calculate risk based on time intervals between updates"""
        # Lower time intervals indicate higher risk
        min_interval = df['time_since_last_update'].min()
        max_interval = df['time_since_last_update'].max()
        
        if max_interval > min_interval:
            # Invert the scale: shorter intervals = higher risk
            df['time_interval_risk'] = ((max_interval - df['time_since_last_update']) / 
                                       (max_interval - min_interval)) * 100
        else:
            df['time_interval_risk'] = 0
            
        # Handle NaN values (first update for each Aadhaar)
        df['time_interval_risk'] = df['time_interval_risk'].fillna(0)
        
        return df
    
    def calculate_center_activity_risk(self, df):
        """Calculate risk based on center activity level"""
        # Centers with much higher than average activity are suspicious
        df['center_activity_risk'] = np.clip(df['center_activity_score'] * 10, 0, 100)
        return df
    
    def calculate_regional_deviation_risk(self, df):
        """Calculate risk based on deviation from regional patterns"""
        # PIN codes with much higher than average activity are suspicious
        df['regional_deviation_risk'] = np.clip(df['regional_activity_score'] * 10, 0, 100)
        return df
    
    def normalize_scores(self, df, column_name):
        """Normalize a score to 0-100 range"""
        if df[column_name].max() != df[column_name].min():
            df[column_name] = ((df[column_name] - df[column_name].min()) / 
                              (df[column_name].max() - df[column_name].min())) * 100
        else:
            df[column_name] = 0
        return df
    
    def calculate_risk_score(self, df_with_predictions):
        """Calculate overall risk score combining multiple factors"""
        df = df_with_predictions.copy()
        
        # Calculate individual risk components
        df = self.calculate_update_frequency_risk(df)
        df = self.calculate_time_interval_risk(df)
        df = self.calculate_center_activity_risk(df)
        df = self.calculate_regional_deviation_risk(df)
        
        # Normalize anomaly score to 0-100 (more negative = higher risk)
        df['normalized_anomaly_score'] = (df['anomaly_score'] - df['anomaly_score'].min()) / \
                                       (df['anomaly_score'].max() - df['anomaly_score'].min()) * 100
        # Invert so that higher values mean higher risk
        df['normalized_anomaly_score'] = 100 - df['normalized_anomaly_score']
        
        # Combine all risk factors using weighted average
        total_weight = sum(self.risk_weights.values())
        
        df['risk_score'] = (
            (df['normalized_anomaly_score'] * self.risk_weights['anomaly_score']) +
            (df['update_frequency_risk'] * self.risk_weights['update_frequency_risk']) +
            (df['time_interval_risk'] * self.risk_weights['time_interval_risk']) +
            (df['center_activity_risk'] * self.risk_weights['center_activity_risk']) +
            (df['regional_deviation_risk'] * self.risk_weights['regional_deviation_risk'])
        ) / total_weight
        
        # Ensure risk score is between 0 and 100
        df['risk_score'] = np.clip(df['risk_score'], 0, 100)
        
        # Create risk categories
        conditions = [
            (df['risk_score'] <= 40),
            (df['risk_score'] > 40) & (df['risk_score'] <= 70),
            (df['risk_score'] > 70)
        ]
        choices = ['Normal', 'Monitor', 'Flag for Review']
        df['risk_category'] = np.select(conditions, choices)
        
        return df
    
    def get_risk_summary(self, df_with_risks):
        """Get summary of risk distribution"""
        summary = {
            'total_records': len(df_with_risks),
            'normal_count': len(df_with_risks[df_with_risks['risk_category'] == 'Normal']),
            'monitor_count': len(df_with_risks[df_with_risks['risk_category'] == 'Monitor']),
            'flag_count': len(df_with_risks[df_with_risks['risk_category'] == 'Flag for Review']),
            'avg_risk_score': df_with_risks['risk_score'].mean(),
            'max_risk_score': df_with_risks['risk_score'].max(),
            'min_risk_score': df_with_risks['risk_score'].min()
        }
        
        # Calculate percentages
        summary['normal_pct'] = round((summary['normal_count'] / summary['total_records']) * 100, 2)
        summary['monitor_pct'] = round((summary['monitor_count'] / summary['total_records']) * 100, 2)
        summary['flag_pct'] = round((summary['flag_count'] / summary['total_records']) * 100, 2)
        
        return summary
    
    def get_high_risk_entities(self, df_with_risks, top_n=10):
        """Get top N high-risk entities"""
        high_risk_df = df_with_risks[
            df_with_risks['risk_category'] == 'Flag for Review'
        ].nlargest(top_n, 'risk_score')
        
        return high_risk_df[['aadhaar_id', 'center_id', 'pin_code', 'risk_score', 
                             'risk_category', 'update_type', 'timestamp']]
    
    def get_suspicious_centers(self, df_with_risks, top_n=10):
        """Get centers with highest average risk scores"""
        center_risks = df_with_risks.groupby('center_id')['risk_score'].agg([
            'mean', 'count', 'max'
        ]).round(2)
        center_risks.columns = ['avg_risk_score', 'update_count', 'max_risk_score']
        center_risks = center_risks.sort_values('avg_risk_score', ascending=False)
        
        return center_risks.head(top_n)
    
    def get_suspicious_regions(self, df_with_risks, top_n=10):
        """Get regions (PIN codes) with highest average risk scores"""
        region_risks = df_with_risks.groupby('pin_code')['risk_score'].agg([
            'mean', 'count', 'max'
        ]).round(2)
        region_risks.columns = ['avg_risk_score', 'update_count', 'max_risk_score']
        region_risks = region_risks.sort_values('avg_risk_score', ascending=False)
        
        return region_risks.head(top_n)


# Comprehensive risk analysis class
class AadhaarRiskAnalyzer:
    def __init__(self):
        self.detector = AadhaarAnomalyDetector(contamination=0.1)
        self.scorer = AadhaarRiskScorer()
        
    def analyze(self, df):
        """Complete risk analysis pipeline"""
        # Step 1: Detect anomalies
        df_with_anomalies = self.detector.predict(df)
        
        # Step 2: Calculate risk scores
        df_with_risks = self.scorer.calculate_risk_score(df_with_anomalies)
        
        return df_with_risks
    
    def generate_alerts(self, df_with_risks, threshold=70):
        """Generate alerts for high-risk records"""
        high_risk_records = df_with_risks[df_with_risks['risk_score'] > threshold]
        
        alerts = []
        for _, row in high_risk_records.iterrows():
            alert = {
                'aadhaar_id': row['aadhaar_id'],
                'center_id': row['center_id'],
                'pin_code': row['pin_code'],
                'update_type': row['update_type'],
                'timestamp': row['timestamp'],
                'risk_score': round(row['risk_score'], 2),
                'risk_category': row['risk_category'],
                'reason': self._determine_risk_reason(row)
            }
            alerts.append(alert)
        
        return alerts
    
    def _determine_risk_reason(self, row):
        """Determine the primary reason for high risk"""
        reasons = []
        
        if row['anomaly_score'] < np.percentile([row['anomaly_score']], 25):
            reasons.append("Anomaly detected by isolation forest")
        
        if row['updates_per_day'] > np.mean([row['updates_per_day']]) * 2:
            reasons.append("High update frequency")
        
        if row['time_since_last_update'] < np.mean([row['time_since_last_update']]) * 0.5:
            reasons.append("Short interval between updates")
        
        if row['center_activity_score'] > 2:
            reasons.append("Suspicious center activity")
        
        if row['regional_activity_score'] > 2:
            reasons.append("Regional pattern deviation")
        
        return "; ".join(reasons) if reasons else "General pattern deviation"


# Example usage
if __name__ == "__main__":
    # Create sample data for testing
    sample_data = {
        'aadhaar_id': ['AADHAR_1234_5678_9012'] * 10 + ['AADHAR_5678_1234_9876'] * 5,
        'update_type': ['Mobile', 'Address', 'Mobile', 'Biometric', 'Address', 
                        'Mobile', 'Mobile', 'Mobile', 'Mobile', 'Mobile',
                        'Address', 'Mobile', 'Biometric', 'Address', 'Photo'],
        'timestamp': pd.date_range(start='2023-01-01', periods=15, freq='H'),
        'pin_code': ['110001', '110002', '110001', '110003', '110001', 
                     '110001', '110001', '110001', '110001', '110001',
                     '201301', '201301', '201301', '201301', '201301'],
        'center_id': ['CENTER_1', 'CENTER_2', 'CENTER_1', 'CENTER_3', 'CENTER_1',
                      'CENTER_1', 'CENTER_1', 'CENTER_1', 'CENTER_1', 'CENTER_1',
                      'CENTER_5', 'CENTER_5', 'CENTER_5', 'CENTER_5', 'CENTER_5']
    }
    df_sample = pd.DataFrame(sample_data)
    
    # Initialize analyzer
    analyzer = AadhaarRiskAnalyzer()
    
    # First, we need to fit the detector
    analyzer.detector.fit(df_sample)
    
    # Perform complete analysis
    df_analyzed = analyzer.analyze(df_sample)
    
    print("Risk Analysis Results:")
    print(f"Total records: {len(df_analyzed)}")
    
    # Print risk summary
    summary = analyzer.scorer.get_risk_summary(df_analyzed)
    print(f"\nRisk Summary: {summary}")
    
    # Print top high-risk entities
    high_risk = analyzer.scorer.get_high_risk_entities(df_analyzed, top_n=5)
    print(f"\nTop High-Risk Entities:\n{high_risk}")
    
    # Generate alerts
    alerts = analyzer.generate_alerts(df_analyzed)
    print(f"\nNumber of alerts generated: {len(alerts)}")
    if alerts:
        print("Sample alerts:")
        for i, alert in enumerate(alerts[:3]):
            print(f"  {i+1}. {alert}")