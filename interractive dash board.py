import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from datetime import datetime

# --- 1. SETTINGS & THEMING ---
st.set_page_config(
    page_title="Executive Insights 2026",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS to make it look modern
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    </style>
    """, unsafe_allow_html=True)

# --- 2. DATA ENGINE (High Performance) ---
@st.cache_data(ttl=600) # Cache for 10 minutes
def load_and_process_data():
    """
    Replace this block with your actual data loading:
    df = pd.read_csv("your_file.csv")
    """
    dates = pd.date_range(start="2024-01-01", end="2026-01-01", freq="D")
    df = pd.DataFrame({
        "Date": np.repeat(dates, 2),
        "Product": ["Cloud Core", "Edge AI"] * len(dates),
        "Revenue": np.random.randint(200, 1500, len(dates)*2),
        "Region": np.random.choice(["EMEA", "APAC", "AMER", "LATAM"], len(dates)*2),
        "Satisfaction": np.random.uniform(3.5, 5.0, len(dates)*2)
    })
    df['Date'] = pd.to_datetime(df['Date'])
    return df

df = load_and_process_data()

# --- 3. SESSION STATE (The 'Memory') ---
if 'view_count' not in st.session_state:
    st.session_state.view_count = 0
st.session_state.view_count += 1

# --- 4. SIDEBAR NAVIGATION & FILTERS ---
with st.sidebar:
    st.title("Settings")
    st.image("https://via.placeholder.com/150", caption="Module 6 Project")
    
    date_range = st.date_input(
        "Analysis Period",
        value=(df['Date'].min(), df['Date'].max()),
        min_value=df['Date'].min(),
        max_value=df['Date'].max()
    )
    
    selected_regions = st.multiselect(
        "Focus Regions",
        options=df["Region"].unique(),
        default=df["Region"].unique()
    )

# Filter Data
mask = (df["Date"].dt.date >= date_range[0]) & \
       (df["Date"].dt.date <= date_range[1]) & \
       (df["Region"].isin(selected_regions))
df_selection = df.loc[mask]

# --- 5. DASHBOARD MAIN UI ---
st.title("📈 Strategic Performance Dashboard")
st.markdown(f"*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')} | Session Views: {st.session_state.view_count}*")

# --- KPI Section ---
kpi1, kpi2, kpi3 = st.columns(3)
with kpi1:
    total_rev = df_selection["Revenue"].sum()
    st.metric("Total Revenue", f"${total_rev:,.0f}", delta="+12%")
with kpi2:
    avg_sat = df_selection["Satisfaction"].mean()
    st.metric("User Satisfaction", f"{avg_sat:.2f} / 5.0", delta="-0.5%")
with kpi3:
    active_products = df_selection["Product"].nunique()
    st.metric("Active Portfolios", active_products)

st.divider()

# --- Visualizations Section ---
col_left, col_right = st.columns([2, 1]) # Column width ratio 2:1

with col_left:
    st.subheader("Revenue Trajectory")
    fig_line = px.line(
        df_selection.groupby("Date")[["Revenue"]].sum().reset_index(),
        x="Date", y="Revenue",
        template="plotly_white",
        line_shape="spline",
        color_discrete_sequence=["#00CC96"]
    )
    st.plotly_chart(fig_line, use_container_width=True)

with col_right:
    st.subheader("Revenue by Region")
    fig_pie = px.pie(
        df_selection, values="Revenue", names="Region",
        hole=0.5,
        color_discrete_sequence=px.colors.sequential.RdBu
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# --- 6. ADVANCED INTERACTIVITY ---
st.subheader("Deep Dive Analysis")
tab1, tab2 = st.tabs(["📊 Distribution", "📑 Raw Data"])

with tab1:
    fig_scatter = px.scatter(
        df_selection, x="Revenue", y="Satisfaction",
        color="Product", size="Revenue",
        hover_name="Region", log_x=True, size_max=60
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

with tab2:
    st.dataframe(df_selection, use_container_width=True)
    st.download_button(
        "📥 Export CSV",
        data=df_selection.to_csv(index=False),
        file_name="dashboard_export.csv",
        mime="text/csv"
    )

st.sidebar.success("Dashboard synced with live data.")