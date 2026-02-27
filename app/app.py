import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

# Page Configuration
st.set_page_config(
    page_title="Smart Logistics Analytics", 
    layout="wide",
    page_icon="🚚",
    
)

# ==================== CSS STYLES ====================
st.markdown("""
    <style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    .stApp {
        background: #0a0a0a;
        font-family: 'Space Grotesk', sans-serif;
    }
    
    /* ==================== BRIGHT HEADER ==================== */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #667eea 100%);
        padding: 2.5rem;
        border-radius: 30px;
        margin-bottom: 2rem;
        text-align: center;
        border: 2px solid rgba(255, 255, 255, 0.2);
        box-shadow: 0 20px 40px rgba(102, 126, 234, 0.4), 0 0 0 2px rgba(255,255,255,0.1) inset;
        position: relative;
        overflow: hidden;
        animation: headerPulse 3s infinite;
    }
    
    @keyframes headerPulse {
        0% { box-shadow: 0 20px 40px rgba(102, 126, 234, 0.4); }
        50% { box-shadow: 0 30px 60px rgba(102, 126, 234, 0.8); }
        100% { box-shadow: 0 20px 40px rgba(102, 126, 234, 0.4); }
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.3) 0%, transparent 60%);
        animation: headerGlow 10s linear infinite;
        z-index: 0;
    }
    
    @keyframes headerGlow {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    .main-header h1 {
        color: white;
        font-size: 3.2rem;
        margin: 0;
        font-weight: 800;
        text-shadow: 0 4px 15px rgba(0,0,0,0.3), 0 0 20px rgba(255,255,255,0.5);
        position: relative;
        z-index: 1;
        letter-spacing: 2px;
        background: linear-gradient(135deg, #fff, #f0f0f0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: textShine 3s infinite;
    }
    
    @keyframes textShine {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    .main-header p {
        color: rgba(255, 255, 255, 0.95);
        font-size: 1.2rem;
        margin-top: 0.8rem;
        position: relative;
        z-index: 1;
        text-shadow: 0 2px 10px rgba(0,0,0,0.2);
        font-weight: 500;
        letter-spacing: 1px;
        background: linear-gradient(135deg, #fff, #e0e0e0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Header shine effect */
    .main-header::after {
        content: '';
        position: absolute;
        top: -100%;
        left: -100%;
        width: 50%;
        height: 300%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        transform: rotate(35deg);
        animation: headerShine 6s infinite;
        z-index: 0;
    }
    
    @keyframes headerShine {
        0% { left: -100%; }
        20% { left: 100%; }
        100% { left: 100%; }
    }
    
    /* Sidebar - বিশেষ করে sidebar এর জন্য CSS */
    .css-1d391kg, .css-1wrcr25 {
        background: #0a0a0a !important;
    }
    
    .sidebar-title {
        color: white;
        font-size: 1.2rem;
        font-weight: 600;
        padding: 1rem 0;
        border-bottom: 1px solid #333;
        margin-bottom: 1.5rem;
    }
    
    .filter-section {
        background: #111;
        border: 1px solid #333;
        border-radius: 16px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    
    /* Truck Card */
    .truck-card {
        background: #111;
        border: 1px solid #333;
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        border-left: 5px solid;
    }
    
    .truck-card.In-Transit {
        border-left-color: #4d8cff;
    }
    
    .truck-card.Delivered {
        border-left-color: #00ff87;
    }
    
    .truck-card.Delayed {
        border-left-color: #ff4444;
    }
    
    .truck-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1.5rem;
    }
    
    .truck-name {
        color: white;
        font-size: 1.5rem;
        font-weight: 600;
        margin: 0;
    }
    
    .status-badge {
        padding: 0.25rem 1rem;
        border-radius: 100px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    
    .badge-transit {
        background: rgba(77, 140, 255, 0.15);
        color: #4d8cff;
        border: 1px solid #4d8cff;
    }
    
    .badge-delivered {
        background: rgba(0, 255, 135, 0.15);
        color: #00ff87;
        border: 1px solid #00ff87;
    }
    
    .badge-delayed {
        background: rgba(255, 68, 68, 0.15);
        color: #ff4444;
        border: 1px solid #ff4444;
    }
    
    /* Info Grid */
    .info-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
        gap: 1rem;
        margin-top: 1rem;
    }
    
    .info-item {
        background: #1a1a1a;
        border: 1px solid #333;
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
    }
    
    .info-label {
        color: #888;
        font-size: 0.8rem;
        text-transform: uppercase;
        margin-bottom: 0.5rem;
    }
    
    .info-value {
        color: white;
        font-size: 1.2rem;
        font-weight: 600;
    }
    
    /* AI Insights Card - Bright Version */
    .ai-card {
        background: linear-gradient(135deg, #1e3a5f, #2b4c7c);
        border: 2px solid #4d9fff;
        border-radius: 24px;
        padding: 1.8rem;
        margin: 1.5rem 0;
        box-shadow: 0 10px 30px rgba(77, 159, 255, 0.4);
        position: relative;
        overflow: hidden;
    }

    .ai-card::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
        animation: rotate 15s linear infinite;
    }

    @keyframes rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }

    .ai-title {
        color: #ffffff;
        font-size: 1.4rem;
        font-weight: 700;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 0.8rem;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
        position: relative;
        z-index: 1;
    }

    .ai-title span {
        font-size: 2rem;
        filter: drop-shadow(0 0 8px #4d9fff);
    }

    .ai-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 1.2rem;
        position: relative;
        z-index: 1;
    }

    .ai-item {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.3);
        border-radius: 16px;
        padding: 1.2rem;
        border-left: 5px solid;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    }

    .ai-item:hover {
        transform: translateY(-5px) scale(1.02);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
        background: rgba(255, 255, 255, 0.25);
    }

    .ai-item.high { 
        border-left-color: #ff6b6b;
        background: linear-gradient(135deg, rgba(255, 107, 107, 0.2), rgba(255, 107, 107, 0.05));
    }
    .ai-item.medium { 
        border-left-color: #ffd93d;
        background: linear-gradient(135deg, rgba(255, 217, 61, 0.2), rgba(255, 217, 61, 0.05));
    }
    .ai-item.low { 
        border-left-color: #6bff6b;
        background: linear-gradient(135deg, rgba(107, 255, 107, 0.2), rgba(107, 255, 107, 0.05));
    }

    .ai-item div {
        color: #ffffff !important;
        font-weight: 500;
        text-shadow: 0 1px 2px rgba(0,0,0,0.2);
        font-size: 1rem;
    }

    .ai-item span {
        font-size: 1.3rem;
        margin-right: 0.5rem;
        filter: drop-shadow(0 2px 4px rgba(0,0,0,0.3));
    }
    
    /* Preview Container */
    .preview-container {
        background: #111;
        border: 1px solid #333;
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1.5rem 0;
    }
    
    .section-title {
        color: white;
        font-size: 1.2rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    /* Metric Cards */
    .metrics-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 1rem;
        margin: 1.5rem 0;
    }
    
    .metric-card {
        background: #111;
        border: 1px solid #333;
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        transition: transform 0.2s;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        border-color: #4d8cff;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: white;
    }
    
    .metric-label {
        color: #888;
        font-size: 0.8rem;
        text-transform: uppercase;
        margin-top: 0.5rem;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 2rem;
        color: #444;
        border-top: 1px solid #333;
        margin-top: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# ==================== HEADER ====================
st.markdown("""
    <div class="main-header">
        <h1>🚚 SMART LOGISTICS ANALYTICS PLATFORM</h1>
        <p>AI-Powered Supply Chain Intelligence • Real-Time Analytics • Enterprise Solutions</p>
    </div>
""", unsafe_allow_html=True)

# ==================== LOAD DATA ====================
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('data/smart_logistics_dataset.csv')
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
        df['Hour'] = df['Timestamp'].dt.hour
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

df = load_data()
if df.empty:
    st.stop()

# ==================== AI MODEL ====================
@st.cache_resource
def train_model(df):
    feature_cols = ['Temperature', 'Humidity', 'Waiting_Time', 'Hour']
    le = LabelEncoder()
    df['Traffic_Encoded'] = le.fit_transform(df['Traffic_Status'])
    feature_cols.append('Traffic_Encoded')
    
    X = df[feature_cols].dropna()
    y = df.loc[X.index, 'Logistics_Delay']
    
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    accuracy = model.score(X, y) * 100
    
    return model, le, feature_cols, accuracy

model, le_traffic, feature_cols, model_accuracy = train_model(df)

# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown('<div class="sidebar-title">📊 ANALYTICS CONTROLS</div>', unsafe_allow_html=True)
    
    # Date Range
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    st.markdown("### 📅 Date Range")
    min_date = df['Timestamp'].min().date()
    max_date = df['Timestamp'].max().date()
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("From", min_date, key="start")
    with col2:
        end_date = st.date_input("To", max_date, key="end")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Truck Selection
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    st.markdown("### 🚛 Truck Selection")
    
    all_trucks = sorted(df['Asset_ID'].unique())
    
    if 'selected_truck' not in st.session_state:
        st.session_state.selected_truck = 'All Trucks'
    
    # All Trucks button
    if st.button("📋 All Trucks", use_container_width=True):
        st.session_state.selected_truck = 'All Trucks'
        st.rerun()
    st.caption(f"Total: {len(all_trucks)} trucks")
    
    st.markdown("<hr style='border-color: #333;'>", unsafe_allow_html=True)
    
    # Individual truck buttons
    for truck in all_trucks[:8]:
        status = df[df['Asset_ID'] == truck].iloc[-1]['Shipment_Status']
        if st.button(f"{truck} • {status}", key=f"btn_{truck}", use_container_width=True):
            st.session_state.selected_truck = truck
            st.rerun()
    
    if len(all_trucks) > 8:
        st.caption(f"... and {len(all_trucks)-8} more")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Filters
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    st.markdown("### 📍 Filters")
    selected_status = st.selectbox("Status", ['All'] + df['Shipment_Status'].unique().tolist())
    selected_traffic = st.selectbox("Traffic", ['All'] + df['Traffic_Status'].unique().tolist())
    st.markdown('</div>', unsafe_allow_html=True)
    
    # AI Model Info
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    st.markdown("### 🤖 AI Model")
    st.metric("Accuracy", f"{model_accuracy:.1f}%")
    st.markdown('</div>', unsafe_allow_html=True)

# ==================== FILTER DATA ====================
filtered_df = df[
    (df['Timestamp'] >= pd.Timestamp(start_date)) & 
    (df['Timestamp'] <= pd.Timestamp(end_date) + pd.Timedelta(days=1))
]

if st.session_state.selected_truck != 'All Trucks':
    filtered_df = filtered_df[filtered_df['Asset_ID'] == st.session_state.selected_truck]

if selected_status != 'All':
    filtered_df = filtered_df[filtered_df['Shipment_Status'] == selected_status]

if selected_traffic != 'All':
    filtered_df = filtered_df[filtered_df['Traffic_Status'] == selected_traffic]

# ==================== 1. SELECTED TRUCK INFO ====================
if st.session_state.selected_truck != 'All Trucks' and len(filtered_df) > 0:
    latest = filtered_df.iloc[-1]
    status = latest['Shipment_Status']
    
    # Status class for card
    status_class = status.replace(' ', '-')
    
    # Badge class
    if status == 'In Transit':
        badge_class = 'badge-transit'
    elif status == 'Delivered':
        badge_class = 'badge-delivered'
    else:
        badge_class = 'badge-delayed'
    
    
    
    # ==================== 2. AI INSIGHTS ====================
    st.markdown("""
        <div class="ai-card">
            <div class="ai-title">
                <span>🧠</span> AI-POWERED INSIGHTS
            </div>
            <div class="ai-grid">
    """, unsafe_allow_html=True)
    
    # 1. Delay Risk Prediction
    pred_features = pd.DataFrame([[
        latest['Temperature'],
        latest['Humidity'],
        latest['Waiting_Time'],
        latest['Hour'],
        le_traffic.transform([latest['Traffic_Status']])[0]
    ]], columns=feature_cols)
    
    risk = model.predict_proba(pred_features)[0][1] * 100
    
    if risk > 70:
        risk_level = "high"
        risk_text = f"🔴 HIGH RISK: Delay probability {risk:.1f}%"
    elif risk > 40:
        risk_level = "medium"
        risk_text = f"🟡 MEDIUM RISK: Delay probability {risk:.1f}%"
    else:
        risk_level = "low"
        risk_text = f"🟢 LOW RISK: Delay probability {risk:.1f}%"
    
    # 2. Performance Analysis
    recent_delays = filtered_df['Logistics_Delay'].tail(5).mean() * 100
    overall_delays = filtered_df['Logistics_Delay'].mean() * 100
    
    if recent_delays > overall_delays + 20:
        perf_level = "high"
        perf_text = "📉 PERFORMANCE: Declining rapidly"
    elif recent_delays > overall_delays + 10:
        perf_level = "medium"
        perf_text = "📊 PERFORMANCE: Slight decline"
    else:
        perf_level = "low"
        perf_text = "📈 PERFORMANCE: Stable/Improving"
    
    # 3. Traffic Impact
    if latest['Traffic_Status'] in ['Jam']:
        traffic_level = "high"
        traffic_text = f"🚦 TRAFFIC: Severe - {latest['Traffic_Status']}"
    elif latest['Traffic_Status'] in ['Heavy']:
        traffic_level = "medium"
        traffic_text = f"🚦 TRAFFIC: Moderate - {latest['Traffic_Status']}"
    else:
        traffic_level = "low"
        traffic_text = f"🚦 TRAFFIC: Light - {latest['Traffic_Status']}"
    
    # 4. Efficiency Score
    efficiency = latest['Asset_Utilization'] * (1 - latest['Logistics_Delay'])
    
    if efficiency > 80:
        eff_level = "low"
        eff_text = f"⚡ EFFICIENCY: Excellent ({efficiency:.1f}%)"
    elif efficiency > 60:
        eff_level = "medium"
        eff_text = f"⚡ EFFICIENCY: Good ({efficiency:.1f}%)"
    elif efficiency > 40:
        eff_level = "medium"
        eff_text = f"⚡ EFFICIENCY: Average ({efficiency:.1f}%)"
    else:
        eff_level = "high"
        eff_text = f"⚡ EFFICIENCY: Low ({efficiency:.1f}%)"
    
    # 5. Weather Impact
    if latest['Temperature'] > 30:
        weather_level = "medium"
        weather_text = f"🌡️ WEATHER: High temperature"
    elif latest['Temperature'] < 10:
        weather_level = "medium"
        weather_text = f"🌡️ WEATHER: Low temperature"
    else:
        weather_level = "low"
        weather_text = f"🌡️ WEATHER: Normal temperature"
    
    # 6. Recommendation
    if risk > 70:
        rec_level = "high"
        rec_text = "💡 ACTION: Consider alternative route"
    elif latest['Traffic_Status'] in ['Jam', 'Heavy']:
        rec_level = "medium"
        rec_text = "💡 ACTION: Monitor traffic closely"
    else:
        rec_level = "low"
        rec_text = "💡 ACTION: Continue normal operation"
    
    # Display insights in 2 columns (3 rows)
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f'<div class="ai-item {risk_level}"><div style="color: white;">{risk_text}</div></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="ai-item {traffic_level}"><div style="color: white;">{traffic_text}</div></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="ai-item {weather_level}"><div style="color: white;">{weather_text}</div></div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'<div class="ai-item {perf_level}"><div style="color: white;">{perf_text}</div></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="ai-item {eff_level}"><div style="color: white;">{eff_text}</div></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="ai-item {rec_level}"><div style="color: white;">{rec_text}</div></div>', unsafe_allow_html=True)
    
    st.markdown("</div></div>", unsafe_allow_html=True)

else:
    # যদি কোনো ট্রাক সিলেক্ট না করা হয়
    st.markdown("""
        <div style="background: #111; border: 1px solid #333; border-radius: 20px; padding: 3rem; text-align: center; margin: 2rem 0;">
            <h2 style="color: #666;">👈 Select a truck from sidebar to view insights</h2>
        </div>
    """, unsafe_allow_html=True)

# ==================== 3. DATA PREVIEW ====================
if len(filtered_df) > 0:
    st.markdown("""
        <div class="preview-container">
            <div class="section-title">📋 TRIP HISTORY</div>
    """, unsafe_allow_html=True)
    
    preview_df = filtered_df.head(10).copy()
    preview_df['Status'] = preview_df['Shipment_Status'].apply(
        lambda x: f'🟡 {x}' if x == 'In Transit' else f'🟢 {x}' if x == 'Delivered' else f'🔴 {x}'
    )
    
    st.dataframe(
        preview_df[['Timestamp', 'Asset_ID', 'Status', 'Temperature', 'Humidity', 
                    'Traffic_Status', 'Waiting_Time', 'Inventory_Level']],
        use_container_width=True,
        hide_index=True
    )
    st.caption(f"Showing {len(preview_df)} of {len(filtered_df)} records")
    st.markdown('</div>', unsafe_allow_html=True)

# ==================== 4. STATUS METRICS ====================
if len(filtered_df) > 0:
    col1, col2, col3 = st.columns(3)
    
    with col1:
        transit = len(filtered_df[filtered_df['Shipment_Status'] == 'In Transit'])
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{transit}</div>
                <div class="metric-label">IN TRANSIT</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        delivered = len(filtered_df[filtered_df['Shipment_Status'] == 'Delivered'])
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{delivered}</div>
                <div class="metric-label">DELIVERED</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        delayed = len(filtered_df[filtered_df['Shipment_Status'] == 'Delayed'])
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{delayed}</div>
                <div class="metric-label">DELAYED</div>
            </div>
        """, unsafe_allow_html=True)

# ==================== FOOTER ====================
st.markdown(f"""
    <div class="footer">
        <div>🚚 SMART LOGISTICS ANALYTICS PLATFORM</div>
        <div style="font-size: 0.8rem; margin-top: 0.5rem;">AI Model Accuracy: {model_accuracy:.1f}% | Real-Time Analytics</div>
        <div style="color: #333; margin-top: 1rem;">© 2024 All Rights Reserved</div>
    </div>
""", unsafe_allow_html=True)