import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Import our custom modules
from data_generator import generate_mock_aadhaar_data
from anomaly_detection import AadhaarAnomalyDetector
from risk_scoring import AadhaarRiskAnalyzer
from feature_engineering import AadhaarFeatureEngineer
from data_converter import load_and_convert_aadhaar_data
from biometric_feature_engineering import AadhaarBiometricFeatureEngineer

# Set page configuration
st.set_page_config(
    page_title="Aadhaar Integrity Shield - Anomaly Detection Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f4e79;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #4472c4;
        margin-top: 1rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f8ff;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #4472c4;
    }
    .anomaly-highlight {
        background-color: #fff2cc;
        padding: 0.5rem;
        border-radius: 0.3rem;
        border-left: 3px solid #ffc000;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<div class="main-header">🛡️ Aadhaar Integrity Shield - Proactive Anomaly Detection</div>', 
            unsafe_allow_html=True)

# Sidebar for controls
st.sidebar.header("📊 Dashboard Controls")

# Data source selection
st.sidebar.subheader("Data Source")
data_source = st.sidebar.radio("Select Data Source", 
                              options=["Mock Data", "Real Aadhaar Biometric Data", "Upload CSV File"],
                              index=0)

if data_source == "Mock Data":
    # Mock data generation options
    st.sidebar.subheader("Mock Data Settings")
    num_records = st.sidebar.slider("Number of Records to Generate", 
                                    min_value=1000, 
                                    max_value=20000, 
                                    value=5000, 
                                    step=1000)

elif data_source == "Upload CSV File":
    # File upload option
    st.sidebar.subheader("Upload Custom Data")
    uploaded_file = st.sidebar.file_uploader(
        "Choose a CSV file", 
        type="csv",
        accept_multiple_files=False,
        help="Upload a CSV file with columns: date, state, district, pincode, bio_age_5_17, bio_age_17_"
    )

# Model parameters
st.sidebar.subheader("Model Settings")
contamination = st.sidebar.slider("Expected Anomaly Rate (%)", 
                                  min_value=1, 
                                  max_value=20, 
                                  value=10, 
                                  step=1) / 100

# Initialize session state
if 'data_generated' not in st.session_state:
    st.session_state.data_generated = False
if 'df_processed' not in st.session_state:
    st.session_state.df_processed = None
if 'analyzer' not in st.session_state:
    st.session_state.analyzer = None

# Generate data button
if st.sidebar.button("🔄 Load/Generate Data"):
    if data_source == "Mock Data":
        with st.spinner("Generating mock Aadhaar data..."):
            df = generate_mock_aadhaar_data(num_records)
            st.session_state.df_processed = df
            st.session_state.data_generated = True
            
            # Initialize and fit the analyzer
            analyzer = AadhaarRiskAnalyzer()
            analyzer.detector.fit(df)
            st.session_state.analyzer = analyzer
            
        st.success(f"Generated {len(df)} mock records successfully!")
    
    elif data_source == "Real Aadhaar Biometric Data":
        with st.spinner("Loading and processing real Aadhaar biometric data..."):
            try:
                # Load real data
                df = load_and_convert_aadhaar_data("api_data_aadhar_biometric")
                st.session_state.df_processed = df
                st.session_state.data_generated = True
                
                # Initialize analyzer with biometric-aware feature engineering
                analyzer = AadhaarRiskAnalyzer()
                
                # Replace the default feature engineer with biometric-aware one
                analyzer.detector.feature_engineer = AadhaarBiometricFeatureEngineer()
                
                # Fit the detector to the real data
                analyzer.detector.fit(df)
                st.session_state.analyzer = analyzer
                
                st.success(f"Loaded and processed {len(df)} real Aadhaar records successfully!")
                
            except Exception as e:
                st.error(f"Error loading real data: {str(e)}")
                st.stop()
        
        st.success(f"Processed {len(df)} real Aadhaar biometric records successfully!")
    
    elif data_source == "Upload CSV File":
        if uploaded_file is not None:
            with st.spinner("Processing uploaded data..."):
                try:
                    # Read the uploaded CSV file
                    df = pd.read_csv(uploaded_file)
                    
                    # Validate required columns for biometric data
                    required_columns = ['date', 'state', 'district', 'pincode', 'bio_age_5_17', 'bio_age_17_']
                    missing_columns = [col for col in required_columns if col not in df.columns]
                    
                    if missing_columns:
                        st.error(f"Missing required columns: {missing_columns}")
                        st.stop()
                    
                    # Convert the uploaded data to system format
                    from data_converter import AadhaarDataConverter
                    converter = AadhaarDataConverter()
                    df = converter.convert_to_system_format(df)
                    
                    st.session_state.df_processed = df
                    st.session_state.data_generated = True
                    
                    # Initialize analyzer with biometric-aware feature engineering
                    analyzer = AadhaarRiskAnalyzer()
                    
                    # Replace the default feature engineer with biometric-aware one
                    analyzer.detector.feature_engineer = AadhaarBiometricFeatureEngineer()
                    
                    # Fit the detector to the uploaded data
                    analyzer.detector.fit(df)
                    st.session_state.analyzer = analyzer
                    
                    st.success(f"Uploaded and processed {len(df)} records successfully!")
                    
                except Exception as e:
                    st.error(f"Error processing uploaded file: {str(e)}")
                    st.stop()
        else:
            st.warning("Please upload a CSV file first.")
            st.stop()

# Main content
if not st.session_state.data_generated:
    st.info("👆 Please load/generate data using the sidebar controls to begin analysis.")
    
    # Show system overview
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**🎯 Objectives**")
        st.write("- Improve system integrity")
        st.write("- Early warning signals")
        st.write("- Reduce fraud & misuse")
        st.write("- Data-driven insights")
    
    with col2:
        st.markdown("**🧩 Core Features**")
        st.write("- Real-time anomaly detection")
        st.write("- Risk scoring (0-100)")
        st.write("- Pattern analysis")
        st.write("- Visualization dashboard")
    
    with col3:
        st.markdown("**📊 Anomaly Types**")
        st.write("- Repeated updates")
        st.write("- Unusual frequency")
        st.write("- Suspicious centers")
        st.write("- Regional spikes")
else:
    # Process data if not already done
    df = st.session_state.df_processed
    analyzer = st.session_state.analyzer
    
    with st.spinner("Analyzing data for anomalies..."):
        df_analyzed = analyzer.analyze(df)
        alerts = analyzer.generate_alerts(df_analyzed)
    
    # Metrics section
    st.subheader("📈 System Overview")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(label="Total Updates", value=len(df))
    with col2:
        anomaly_count = df_analyzed['is_anomaly'].sum()
        st.metric(label="Anomalies Detected", value=anomaly_count, 
                 delta=f"{(anomaly_count/len(df)*100):.1f}%")
    with col3:
        high_risk_count = len(df_analyzed[df_analyzed['risk_score'] > 70])
        st.metric(label="High Risk Cases", value=high_risk_count)
    with col4:
        avg_risk = df_analyzed['risk_score'].mean()
        st.metric(label="Avg Risk Score", value=f"{avg_risk:.1f}/100")
    with col5:
        alert_count = len(alerts)
        st.metric(label="Active Alerts", value=alert_count)
    
    # Tabs for different views
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🏠 Dashboard", "🗺️ Heatmaps", "📊 Trends", "🔍 Details", "🚨 Alerts"])
    
    with tab1:
        st.subheader("Risk Distribution")
        
        # Risk category pie chart
        risk_counts = df_analyzed['risk_category'].value_counts()
        fig_pie = px.pie(values=risk_counts.values, 
                         names=risk_counts.index,
                         title="Risk Category Distribution",
                         color_discrete_sequence=px.colors.sequential.Viridis)
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
        
        # Anomaly score distribution
        fig_hist = px.histogram(df_analyzed, x='anomaly_score', nbins=50,
                               title="Distribution of Anomaly Scores",
                               color_discrete_sequence=['#FF6B6B'])
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with tab2:
        st.subheader("Regional Activity Heatmap")
        
        # Create heatmap of PIN code activity
        daily_pin_activity = df.groupby([df['timestamp'].dt.date, 'pin_code']).size().reset_index(name='update_count')
        
        # Limit to top 20 PIN codes for better visualization
        top_pins = df['pin_code'].value_counts().head(20).index
        filtered_data = daily_pin_activity[daily_pin_activity['pin_code'].isin(top_pins)]
        
        fig_heatmap = px.density_heatmap(
            filtered_data, 
            x='timestamp', 
            y='pin_code', 
            z='update_count',
            title="Update Activity by Date and Region (Top 20 PIN Codes)",
            labels=dict(x="Date", y="PIN Code", z="Update Count"),
            color_continuous_scale='Viridis'
        )
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
        st.subheader("Center Activity Map")
        center_activity = df.groupby(['center_id']).size().reset_index(name='update_count')
        center_activity = center_activity.sort_values('update_count', ascending=False).head(15)
        
        fig_bar = px.bar(center_activity, x='update_count', y='center_id',
                        orientation='h', title="Top Active Centers",
                        color_discrete_sequence=['#2ECC71'])
        st.plotly_chart(fig_bar, use_container_width=True)
    
    with tab3:
        st.subheader("Temporal Trends")
        
        # Daily update trends
        daily_updates = df.groupby(df['timestamp'].dt.date).size().reset_index(name='count')
        fig_daily = px.line(daily_updates, x='timestamp', y='count',
                           title="Daily Update Trends",
                           labels={'timestamp': 'Date', 'count': 'Number of Updates'},
                           color_discrete_sequence=['#9B59B6'])
        st.plotly_chart(fig_daily, use_container_width=True)
        
        # Hourly pattern
        hourly_pattern = df.groupby(df['timestamp'].dt.hour).size().reset_index(name='count')
        fig_hourly = px.bar(hourly_pattern, x='timestamp', y='count',
                           title="Hourly Update Pattern",
                           labels={'timestamp': 'Hour of Day', 'count': 'Number of Updates'},
                           color_discrete_sequence=['#F39C12'])
        fig_hourly.update_xaxes(dtick=1)
        st.plotly_chart(fig_hourly, use_container_width=True)
    
    with tab4:
        st.subheader("Detailed Analysis")
        
        # Update type distribution
        update_type_dist = df['update_type'].value_counts()
        fig_type = px.bar(x=update_type_dist.index, y=update_type_dist.values,
                         title="Distribution of Update Types",
                         labels={'x': 'Update Type', 'y': 'Count'},
                         color_discrete_sequence=['#3498DB'])
        st.plotly_chart(fig_type, use_container_width=True)
        
        # Risk vs anomaly score scatter
        fig_scatter = px.scatter(df_analyzed, x='anomaly_score', y='risk_score',
                                color='risk_category',
                                title="Risk Score vs Anomaly Score",
                                hover_data=['aadhaar_id', 'center_id', 'update_type'])
        st.plotly_chart(fig_scatter, use_container_width=True)
    
    with tab5:
        st.subheader(f"🚨 Active Alerts ({len(alerts)})")
        
        if alerts:
            # Show alerts in a table
            alerts_df = pd.DataFrame(alerts)
            st.dataframe(alerts_df, use_container_width=True)
            
            # Show top high-risk cases
            st.subheader("Top High-Risk Cases")
            high_risk_cases = df_analyzed.nlargest(10, 'risk_score')[[
                'aadhaar_id', 'center_id', 'pin_code', 'update_type', 
                'timestamp', 'risk_score', 'risk_category'
            ]]
            st.dataframe(high_risk_cases, use_container_width=True)
        else:
            st.info("No active alerts at this time. All cases appear to be normal.")
    
    # Detailed statistics
    st.subheader("📋 Detailed Statistics")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Risk Category Breakdown**")
        risk_summary = df_analyzed['risk_category'].value_counts()
        for category, count in risk_summary.items():
            percentage = (count / len(df_analyzed)) * 100
            st.write(f"- **{category}**: {count} ({percentage:.1f}%)")
    
    with col2:
        st.markdown("**Anomaly Patterns**")
        anomaly_patterns = analyzer.detector.analyze_anomaly_patterns(df_analyzed)
        
        if 'update_type_distribution' in anomaly_patterns:
            anomaly_types = anomaly_patterns['update_type_distribution']['anomalies']
            for update_type, count in anomaly_types.items():
                st.write(f"- **{update_type}**: {count} anomalies")
    
    # Download processed data
    st.download_button(
        label="📥 Download Processed Data",
        data=df_analyzed.to_csv(index=False).encode('utf-8'),
        file_name='aadhaar_anomaly_analysis.csv',
        mime='text/csv'
    )

# Footer
st.markdown("---")
st.markdown("<div align='center'>🛡️ Aadhaar Integrity Shield - Proactive Anomaly Detection System</div>", 
            unsafe_allow_html=True)