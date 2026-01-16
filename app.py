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
data_source = st.sidebar.selectbox("Select Data Source", 
                                  options=["Real Aadhaar Biometric Data", "Upload File", "Manual Input"],
                                  index=0)

if data_source == "Upload File":
    # File upload option
    st.sidebar.subheader("Upload Custom Data")
    uploaded_file = st.sidebar.file_uploader(
        "Choose a file", 
        type=["csv", "xlsx", "xls", "json"],
        accept_multiple_files=False,
        help="Upload a file (CSV, Excel, or JSON) with columns: date, state, district, pincode, bio_age_5_17, bio_age_17_"
    )

elif data_source == "Manual Input":
    # Manual input option
    st.sidebar.info("Select 'Manual Input' to enter data below")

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

# Load data button
if st.sidebar.button("🔄 Load Data") or (data_source == "Manual Input" and 'use_manual' in locals() and use_manual):
    if data_source == "Real Aadhaar Biometric Data":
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
    
    elif data_source == "Upload File":
        if uploaded_file is not None:
            with st.spinner("Processing uploaded data..."):
                try:
                    # Read the uploaded file based on its type
                    import io
                    if uploaded_file.name.endswith('.csv'):
                        df = pd.read_csv(uploaded_file)
                    elif uploaded_file.name.endswith(('.xlsx', '.xls')):
                        df = pd.read_excel(uploaded_file)
                    elif uploaded_file.name.endswith('.json'):
                        df = pd.read_json(uploaded_file)
                    else:
                        st.error(f"Unsupported file type: {uploaded_file.name}")
                        st.stop()
                    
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
            st.warning("Please upload a file first.")
            st.stop()
    
    elif data_source == "Manual Input" and manual_input.strip():
        with st.spinner("Processing manual input..."):
            try:
                # Parse the manual input
                import io
                lines = manual_input.strip().split('\n')
                
                # Create DataFrame from manual input
                data_list = []
                for line in lines:
                    if line.strip():
                        parts = line.split(',')
                        if len(parts) >= 6:
                            data_list.append({
                                'date': parts[0].strip(),
                                'state': parts[1].strip(),
                                'district': parts[2].strip(),
                                'pincode': int(parts[3].strip()),
                                'bio_age_5_17': int(parts[4].strip()),
                                'bio_age_17_': int(parts[5].strip())
                            })
                        else:
                            st.error(f"Invalid data format in line: {line}")
                            st.stop()
                
                if not data_list:
                    st.error("No valid data found in manual input.")
                    st.stop()
                
                df = pd.DataFrame(data_list)
                
                # Validate required columns for biometric data
                required_columns = ['date', 'state', 'district', 'pincode', 'bio_age_5_17', 'bio_age_17_']
                missing_columns = [col for col in required_columns if col not in df.columns]
                
                if missing_columns:
                    st.error(f"Missing required columns: {missing_columns}")
                    st.stop()
                
                # Convert the manual input data to system format
                from data_converter import AadhaarDataConverter
                converter = AadhaarDataConverter()
                df = converter.convert_to_system_format(df)
                
                st.session_state.df_processed = df
                st.session_state.data_generated = True
                
                # Initialize analyzer with biometric-aware feature engineering
                analyzer = AadhaarRiskAnalyzer()
                
                # Replace the default feature engineer with biometric-aware one
                analyzer.detector.feature_engineer = AadhaarBiometricFeatureEngineer()
                
                # Fit the detector to the manual input data
                analyzer.detector.fit(df)
                st.session_state.analyzer = analyzer
                
                st.success(f"Processed {len(df)} manual input records successfully!")
                
            except Exception as e:
                st.error(f"Error processing manual input: {str(e)}")
                st.stop()

# Main content
if not st.session_state.data_generated:
    st.info("👆 Please load/generate data using the sidebar controls to begin analysis.")
    
    # Show manual input if Manual Input is selected
    if data_source == "Manual Input":
        st.subheader("Enter Biometric Data Manually")
        
        # Create individual input fields
        col1, col2, col3 = st.columns(3)
        with col1:
            date_input = st.text_input("Date (DD-MM-YYYY):", value="01-01-2023", help="Enter date in DD-MM-YYYY format")
            state_input = st.text_input("State:", value="Maharashtra", help="Enter state name")
        with col2:
            district_input = st.text_input("District:", value="Mumbai", help="Enter district name")
            pincode_input = st.text_input("Pincode:", value="400001", help="Enter pincode")
        with col3:
            bio_age_5_17_input = st.text_input("Bio Age 5-17:", value="5", help="Number of biometric validations for ages 5-17")
            bio_age_17_input = st.text_input("Bio Age 17+:", value="10", help="Number of biometric validations for ages 17+")
        
        # Button to add more rows
        if 'num_rows' not in st.session_state:
            st.session_state.num_rows = 1
        
        if st.button("Add Another Row"):
            st.session_state.num_rows += 1
        
        # Store the first row data
        all_rows_data = [{
            'date': date_input,
            'state': state_input,
            'district': district_input,
            'pincode': pincode_input,
            'bio_age_5_17': bio_age_5_17_input,
            'bio_age_17_': bio_age_17_input
        }]
        
        # Create additional rows if needed
        for i in range(1, st.session_state.num_rows):
            st.markdown(f"---")
            st.subheader(f"Row {i+1}")
            col1, col2, col3 = st.columns(3)
            with col1:
                date_val = st.text_input(f"Date (DD-MM-YYYY) #{i+1}:", value="", key=f"date_{i}", help="Enter date in DD-MM-YYYY format")
                state_val = st.text_input(f"State #{i+1}:", value="", key=f"state_{i}", help="Enter state name")
            with col2:
                district_val = st.text_input(f"District #{i+1}:", value="", key=f"district_{i}", help="Enter district name")
                pincode_val = st.text_input(f"Pincode #{i+1}:", value="", key=f"pincode_{i}", help="Enter pincode")
            with col3:
                bio_age_5_17_val = st.text_input(f"Bio Age 5-17 #{i+1}:", value="", key=f"bio_age_5_17_{i}", help="Number of biometric validations for ages 5-17")
                bio_age_17_val = st.text_input(f"Bio Age 17+ #{i+1}:", value="", key=f"bio_age_17_{i}", help="Number of biometric validations for ages 17+")
            
            if date_val and state_val and district_val and pincode_val and bio_age_5_17_val and bio_age_17_val:
                all_rows_data.append({
                    'date': date_val,
                    'state': state_val,
                    'district': district_val,
                    'pincode': pincode_val,
                    'bio_age_5_17': int(bio_age_5_17_val),
                    'bio_age_17_': int(bio_age_17_val)
                })
        
        if st.button("Process Manual Input"):
            # Process the main row data
            try:
                # Validate and convert the first row inputs
                main_row = {
                    'date': date_input,
                    'state': state_input,
                    'district': district_input,
                    'pincode': int(pincode_input),
                    'bio_age_5_17': int(bio_age_5_17_input),
                    'bio_age_17_': int(bio_age_17_input)
                }
                
                # Add the main row to all data
                processed_data = [main_row]
                
                # Add any additional valid rows
                for i in range(1, st.session_state.num_rows):
                    date_val = st.session_state.get(f'date_{i}', '')
                    state_val = st.session_state.get(f'state_{i}', '')
                    district_val = st.session_state.get(f'district_{i}', '')
                    pincode_val = st.session_state.get(f'pincode_{i}', '')
                    bio_age_5_17_val = st.session_state.get(f'bio_age_5_17_{i}', '')
                    bio_age_17_val = st.session_state.get(f'bio_age_17_{i}', '')
                    
                    if all([date_val, state_val, district_val, pincode_val, bio_age_5_17_val, bio_age_17_val]):
                        processed_data.append({
                            'date': date_val,
                            'state': state_val,
                            'district': district_val,
                            'pincode': int(pincode_val),
                            'bio_age_5_17': int(bio_age_5_17_val),
                            'bio_age_17_': int(bio_age_17_val)
                        })
                
                if not processed_data:
                    st.error("No valid data entered.")
                else:
                    # Create DataFrame
                    df = pd.DataFrame(processed_data)
                    
                    # Validate required columns for biometric data
                    required_columns = ['date', 'state', 'district', 'pincode', 'bio_age_5_17', 'bio_age_17_']
                    missing_columns = [col for col in required_columns if col not in df.columns]
                    
                    if missing_columns:
                        st.error(f"Missing required columns: {missing_columns}")
                        st.stop()
                    
                    # Convert the manual input data to system format
                    from data_converter import AadhaarDataConverter
                    converter = AadhaarDataConverter()
                    df = converter.convert_to_system_format(df)
                    
                    # Fill any missing values in numeric columns with median values
                    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
                    for col in numeric_columns:
                        df[col] = df[col].fillna(df[col].median())
                    
                    st.session_state.df_processed = df
                    st.session_state.data_generated = True
                    
                    # Initialize analyzer with biometric-aware feature engineering
                    analyzer = AadhaarRiskAnalyzer()
                    
                    # Replace the default feature engineer with biometric-aware one
                    analyzer.detector.feature_engineer = AadhaarBiometricFeatureEngineer()
                    
                    # Fit the detector to the manual input data
                    analyzer.detector.fit(df)
                    st.session_state.analyzer = analyzer
                    
                    st.success(f"Processed {len(df)} manual input records successfully!")
                    st.rerun()  # Refresh the page to show the analysis
            except ValueError:
                st.error("Please ensure all numeric fields (pincode, bio_age_5_17, bio_age_17_) contain valid numbers.")
            except Exception as e:
                st.error(f"Error processing manual input: {str(e)}")
        else:
            st.warning("Please enter some data to process.")
    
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