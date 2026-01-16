import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
from feature_engineering import AadhaarFeatureEngineer


class AadhaarAnomalyDetector:
    def __init__(self, contamination=0.1):
        """
        Initialize the anomaly detector
        contamination: Expected proportion of anomalies in the data (0.1 = 10%)
        """
        self.contamination = contamination
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )
        self.feature_engineer = AadhaarFeatureEngineer()
        self.scaler = StandardScaler()
        self.is_fitted = False
        
    def fit(self, df):
        """Fit the anomaly detection model to the data"""
        # Engineer features
        df_engineered, self.numerical_features = self.feature_engineer.engineer_features(df)
        
        # Prepare features for modeling
        X, feature_names = self.feature_engineer.prepare_features_for_modeling(
            df_engineered, self.numerical_features
        )
        
        # Standardize features
        X_scaled = self.scaler.fit_transform(X)
        
        # Fit the isolation forest model
        self.model.fit(X_scaled)
        self.is_fitted = True
        
        # Store the engineered dataframe
        self.df_engineered = df_engineered
        
        return self
    
    def predict(self, df=None):
        """Predict anomalies in the data"""
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction")
        
        if df is not None:
            # If new data is provided, engineer features for it
            df_engineered, _ = self.feature_engineer.engineer_features(df)
            X, _ = self.feature_engineer.prepare_features_for_modeling(
                df_engineered, self.numerical_features
            )
            X_scaled = self.scaler.transform(X)
        else:
            # Use the fitted data
            X, _ = self.feature_engineer.prepare_features_for_modeling(
                self.df_engineered, self.numerical_features
            )
            X_scaled = self.scaler.transform(X)
            df_engineered = self.df_engineered
        
        # Get predictions (-1 for anomaly, 1 for normal)
        predictions = self.model.predict(X_scaled)
        
        # Get anomaly scores (more negative = more anomalous)
        anomaly_scores = self.model.decision_function(X_scaled)
        
        # Add predictions and scores to the dataframe
        df_result = df_engineered.copy()
        df_result['anomaly'] = predictions
        df_result['anomaly_score'] = anomaly_scores
        df_result['is_anomaly'] = (predictions == -1).astype(int)
        
        return df_result
    
    def get_anomaly_summary(self, df_with_predictions):
        """Get summary statistics about detected anomalies"""
        total_records = len(df_with_predictions)
        anomaly_count = df_with_predictions['is_anomaly'].sum()
        anomaly_percentage = (anomaly_count / total_records) * 100
        
        summary = {
            'total_records': total_records,
            'anomaly_count': anomaly_count,
            'anomaly_percentage': round(anomaly_percentage, 2),
            'normal_count': total_records - anomaly_count
        }
        
        return summary
    
    def analyze_anomaly_patterns(self, df_with_predictions):
        """Analyze patterns in detected anomalies"""
        anomalies = df_with_predictions[df_with_predictions['is_anomaly'] == 1]
        normals = df_with_predictions[df_with_predictions['is_anomaly'] == 0]
        
        analysis = {}
        
        # Anomaly patterns by update type
        if 'update_type' in df_with_predictions.columns:
            analysis['update_type_distribution'] = {
                'anomalies': anomalies['update_type'].value_counts().to_dict(),
                'normals': normals['update_type'].value_counts().to_dict()
            }
        
        # Anomaly patterns by center
        if 'center_id' in df_with_predictions.columns:
            top_anomaly_centers = anomalies['center_id'].value_counts().head(10)
            analysis['top_anomaly_centers'] = top_anomaly_centers.to_dict()
        
        # Anomaly patterns by PIN code
        if 'pin_code' in df_with_predictions.columns:
            top_anomaly_pins = anomalies['pin_code'].value_counts().head(10)
            analysis['top_anomaly_pins'] = top_anomaly_pins.to_dict()
        
        # Time patterns in anomalies
        if 'timestamp' in df_with_predictions.columns:
            anomalies['hour'] = pd.to_datetime(anomalies['timestamp']).dt.hour
            analysis['anomaly_hourly_pattern'] = anomalies['hour'].value_counts().sort_index().to_dict()
        
        return analysis
    
    def save_model(self, filepath):
        """Save the trained model"""
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_engineer': self.feature_engineer,
            'numerical_features': self.numerical_features,
            'is_fitted': self.is_fitted
        }
        joblib.dump(model_data, filepath)
    
    def load_model(self, filepath):
        """Load a trained model"""
        model_data = joblib.load(filepath)
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_engineer = model_data['feature_engineer']
        self.numerical_features = model_data['numerical_features']
        self.is_fitted = model_data['is_fitted']


def evaluate_model_performance(y_true, y_pred):
    """Evaluate the performance of the anomaly detection model"""
    # Convert -1, 1 labels to 0, 1 for evaluation
    y_true_binary = (y_true == -1).astype(int)
    y_pred_binary = (y_pred == -1).astype(int)
    
    report = classification_report(y_true_binary, y_pred_binary, output_dict=True)
    cm = confusion_matrix(y_true_binary, y_pred_binary)
    
    return report, cm


# Alternative anomaly detection methods
class StatisticalAnomalyDetector:
    """Alternative statistical approach using Z-score and IQR methods"""
    
    def __init__(self, z_threshold=3, iqr_multiplier=1.5):
        self.z_threshold = z_threshold
        self.iqr_multiplier = iqr_multiplier
        
    def detect_anomalies_zscore(self, df, columns):
        """Detect anomalies using Z-score method"""
        df_copy = df.copy()
        
        for col in columns:
            if col in df.columns:
                z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                df_copy[f'{col}_z_anomaly'] = (z_scores > self.z_threshold).astype(int)
        
        return df_copy
    
    def detect_anomalies_iqr(self, df, columns):
        """Detect anomalies using IQR method"""
        df_copy = df.copy()
        
        for col in columns:
            if col in df.columns:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - (self.iqr_multiplier * IQR)
                upper_bound = Q3 + (self.iqr_multiplier * IQR)
                
                df_copy[f'{col}_iqr_anomaly'] = (
                    (df[col] < lower_bound) | (df[col] > upper_bound)
                ).astype(int)
        
        return df_copy


# Example usage
if __name__ == "__main__":
    # Create sample data for testing
    detector = AadhaarAnomalyDetector(contamination=0.1)
    
    # For demonstration, we'll create a small sample
    # In practice, you would load your actual data
    sample_data = {
        'aadhaar_id': ['AADHAR_1234_5678_9012'] * 10,
        'update_type': ['Mobile', 'Address', 'Mobile', 'Biometric', 'Address', 
                        'Mobile', 'Mobile', 'Mobile', 'Mobile', 'Mobile'],
        'timestamp': pd.date_range(start='2023-01-01', periods=10, freq='H'),
        'pin_code': ['110001', '110002', '110001', '110003', '110001', 
                     '110001', '110001', '110001', '110001', '110001'],
        'center_id': ['CENTER_1', 'CENTER_2', 'CENTER_1', 'CENTER_3', 'CENTER_1',
                      'CENTER_1', 'CENTER_1', 'CENTER_1', 'CENTER_1', 'CENTER_1']
    }
    df_sample = pd.DataFrame(sample_data)
    
    # Fit the model
    detector.fit(df_sample)
    
    # Make predictions
    df_with_anomalies = detector.predict()
    
    print("Anomaly Detection Results:")
    print(f"Total records: {len(df_with_anomalies)}")
    print(f"Anomalies detected: {df_with_anomalies['is_anomaly'].sum()}")
    print(f"Anomaly percentage: {(df_with_anomalies['is_anomaly'].mean()) * 100:.2f}%")
    
    print("\nSample of results:")
    print(df_with_anomalies[['aadhaar_id', 'update_type', 'anomaly_score', 'is_anomaly']].head(10))
    
    # Get anomaly summary
    summary = detector.get_anomaly_summary(df_with_anomalies)
    print(f"\nSummary: {summary}")
    
    # Analyze patterns
    patterns = detector.analyze_anomaly_patterns(df_with_anomalies)
    print(f"\nTop anomaly centers: {patterns.get('top_anomaly_centers', {})}")