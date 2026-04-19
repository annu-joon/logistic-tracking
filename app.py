"""
app.py — AI Logistics Command Center Dashboard.

Main Streamlit application providing:
- Live shipment tracking map (Folium)
- Shipment status table with real-time updates
- Anomaly alerts panel (temperature + delay)
- GenAI-powered natural language querying
- Auto-refresh simulation engine

Author: AI Logistics Tracking Dashboard
"""

import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from datetime import datetime
import time

from utils.constants import (
    ROUTES, STATUS_COLORS, MAP_CENTER_LAT, MAP_CENTER_LNG, MAP_ZOOM,
    TEMP_WARNING_THRESHOLD, TEMP_CRITICAL_THRESHOLD,
    DEFAULT_REFRESH_SECONDS,
)
from utils.db import init_db, get_latest_readings, get_reading_count, clear_all_data
from src.simulator import simulate_tick, seed_initial_data
from src.anomaly_detector import get_all_alerts, update_shipment_statuses
from src.genai_engine import query_shipments, summarize_risks


# ═══════════════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ═══════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="AI Logistics Command Center",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════════════════
# CUSTOM CSS — Premium dark-theme operations dashboard
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
    /* ── Import Google Font ───────────────────────────────────────────── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    * { font-family: 'Inter', sans-serif; }

    /* ── Main header styling ─────────────────────────────────────────── */
    .dashboard-header {
        background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
        padding: 28px 32px;
        border-radius: 16px;
        margin-bottom: 24px;
        border: 1px solid rgba(76, 201, 240, 0.15);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }
    .dashboard-header h1 {
        color: #f8f9fa;
        font-size: 2rem;
        font-weight: 800;
        margin: 0 0 4px 0;
        letter-spacing: -0.5px;
    }
    .dashboard-header .subtitle {
        color: #8ecae6;
        font-size: 0.95rem;
        font-weight: 400;
    }
    .dashboard-header .live-badge {
        display: inline-block;
        background: #2ecc71;
        color: #fff;
        padding: 3px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        animation: pulse-green 2s infinite;
        margin-left: 12px;
        vertical-align: middle;
    }
    @keyframes pulse-green {
        0%, 100% { box-shadow: 0 0 0 0 rgba(46, 204, 113, 0.5); }
        50% { box-shadow: 0 0 0 8px rgba(46, 204, 113, 0); }
    }

    /* ── Section headers ─────────────────────────────────────────────── */
    .section-header {
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 20px 0 12px 0;
    }
    .section-header h3 {
        color: #f8f9fa;
        font-weight: 700;
        margin: 0;
        font-size: 1.15rem;
    }
    .section-header .badge {
        background: #e74c3c;
        color: #fff;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
    }

    /* ── Alert cards ─────────────────────────────────────────────────── */
    .alert-card {
        padding: 14px 16px;
        border-radius: 10px;
        margin-bottom: 10px;
        border-left: 4px solid;
        font-size: 0.88rem;
        line-height: 1.5;
    }
    .alert-critical {
        background: rgba(231, 76, 60, 0.12);
        border-left-color: #e74c3c;
        color: #fab1a0;
    }
    .alert-warning {
        background: rgba(243, 156, 18, 0.12);
        border-left-color: #f39c12;
        color: #fdebd0;
    }

    /* ── Status badges ───────────────────────────────────────────────── */
    .status-badge {
        display: inline-block;
        padding: 3px 12px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .status-on_schedule { background: rgba(46, 204, 113, 0.2); color: #2ecc71; }
    .status-warning { background: rgba(243, 156, 18, 0.2); color: #f39c12; }
    .status-delayed { background: rgba(231, 76, 60, 0.2); color: #e74c3c; }
    .status-alert { background: rgba(231, 76, 60, 0.3); color: #ff6b6b; }
    .status-delivered { background: rgba(52, 152, 219, 0.2); color: #3498db; }

    /* ── GenAI section ───────────────────────────────────────────────── */
    .genai-container {
        background: linear-gradient(135deg, #1a1c23 0%, #2b3035 100%);
        padding: 24px;
        border-radius: 14px;
        border: 1px solid rgba(76, 201, 240, 0.1);
        margin-top: 8px;
    }
    .genai-response {
        background: rgba(76, 201, 240, 0.06);
        padding: 18px 20px;
        border-radius: 12px;
        border: 1px solid rgba(76, 201, 240, 0.12);
        color: #d4e5f7;
        line-height: 1.7;
        font-size: 0.92rem;
    }

    /* ── KPI mini cards ──────────────────────────────────────────────── */
    .kpi-mini {
        background: rgba(76, 201, 240, 0.06);
        padding: 16px;
        border-radius: 12px;
        text-align: center;
        border: 1px solid rgba(76, 201, 240, 0.1);
    }
    .kpi-mini .value {
        font-size: 1.8rem;
        font-weight: 800;
        color: #4cc9f0;
    }
    .kpi-mini .label {
        font-size: 0.8rem;
        color: #8ecae6;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 4px;
    }

    /* ── Table styling ───────────────────────────────────────────────── */
    .shipment-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.88rem;
    }
    .shipment-table th {
        background: rgba(76, 201, 240, 0.08);
        color: #8ecae6;
        padding: 10px 14px;
        text-align: left;
        font-weight: 600;
        text-transform: uppercase;
        font-size: 0.75rem;
        letter-spacing: 0.5px;
        border-bottom: 1px solid rgba(76, 201, 240, 0.1);
    }
    .shipment-table td {
        padding: 10px 14px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.04);
        color: #d4e5f7;
    }
    .shipment-table tr:hover td {
        background: rgba(76, 201, 240, 0.04);
    }

    /* ── Misc ─────────────────────────────────────────────────────────── */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4cc9f0 0%, #4361ee 100%);
        border: none;
        font-weight: 600;
    }
    div[data-testid="stMetric"] {
        background: rgba(76, 201, 240, 0.06);
        padding: 14px 18px;
        border-radius: 12px;
        border: 1px solid rgba(76, 201, 240, 0.08);
    }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
# INITIALIZATION
# ═══════════════════════════════════════════════════════════════════════════
init_db()

# Session state management
if "simulation_running" not in st.session_state:
    st.session_state.simulation_running = False
if "tick" not in st.session_state:
    st.session_state.tick = 0
if "initialized" not in st.session_state:
    # Seed initial data on first load
    if get_reading_count() == 0:
        seed_initial_data(num_ticks=12)
        st.session_state.tick = 12
    else:
        # Resume from existing data
        st.session_state.tick = max(12, get_reading_count() // 5)
    st.session_state.initialized = True


# ═══════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## ⚙️ Control Panel")
    st.divider()

    # Simulation controls
    st.markdown("### 🔄 Simulation")

    col_start, col_stop = st.columns(2)
    with col_start:
        if st.button("▶ Start", use_container_width=True, type="primary",
                      disabled=st.session_state.simulation_running):
            st.session_state.simulation_running = True
            st.rerun()
    with col_stop:
        if st.button("⏹ Stop", use_container_width=True,
                      disabled=not st.session_state.simulation_running):
            st.session_state.simulation_running = False
            st.rerun()

    if st.button("🗑️ Reset Data", use_container_width=True):
        clear_all_data()
        st.session_state.tick = 0
        st.session_state.initialized = False
        st.session_state.simulation_running = False
        st.rerun()

    refresh_interval = st.slider(
        "Refresh interval (seconds)",
        min_value=3, max_value=15, value=DEFAULT_REFRESH_SECONDS
    )

    st.divider()

    # Threshold controls
    st.markdown("### 🌡️ Thresholds")
    temp_threshold_display = st.number_input(
        "Temp Warning (°C)", value=TEMP_WARNING_THRESHOLD, step=0.5,
        disabled=True, help="Configured in utils/constants.py"
    )
    temp_critical_display = st.number_input(
        "Temp Critical (°C)", value=TEMP_CRITICAL_THRESHOLD, step=0.5,
        disabled=True, help="Configured in utils/constants.py"
    )

    st.divider()

    # Stats
    st.markdown("### 📊 System Stats")
    total_readings = get_reading_count()
    st.markdown(f"**Total Readings:** {total_readings:,}")
    st.markdown(f"**Simulation Tick:** {st.session_state.tick}")
    st.markdown(f"**Active Shipments:** {len(ROUTES)}")


# ═══════════════════════════════════════════════════════════════════════════
# SIMULATE DATA (if running)
# ═══════════════════════════════════════════════════════════════════════════
if st.session_state.simulation_running:
    simulate_tick(st.session_state.tick, total_ticks=100)
    st.session_state.tick += 1


# ═══════════════════════════════════════════════════════════════════════════
# LOAD CURRENT DATA
# ═══════════════════════════════════════════════════════════════════════════
latest_df = get_latest_readings()
if not latest_df.empty:
    latest_df = update_shipment_statuses(latest_df)
alerts = get_all_alerts(latest_df) if not latest_df.empty else []


# ═══════════════════════════════════════════════════════════════════════════
# HEADER
# ═══════════════════════════════════════════════════════════════════════════
sim_status = "LIVE" if st.session_state.simulation_running else "PAUSED"
sim_badge_color = "#2ecc71" if st.session_state.simulation_running else "#f39c12"

st.markdown(f"""
<div class="dashboard-header">
    <h1>🚚 AI Logistics Command Center
        <span class="live-badge" style="background: {sim_badge_color};">
            {'● LIVE' if st.session_state.simulation_running else '⏸ PAUSED'}
        </span>
    </h1>
    <div class="subtitle">
        Real-time shipment monitoring • Anomaly detection • AI-powered insights
        &nbsp;|&nbsp; {datetime.now().strftime('%d %b %Y, %I:%M:%S %p')}
    </div>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
# KPI ROW
# ═══════════════════════════════════════════════════════════════════════════
if not latest_df.empty:
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    active_count = len(latest_df[latest_df["status"] != "delivered"])
    on_schedule_count = len(latest_df[latest_df["status"] == "on_schedule"])
    alert_count = len(alerts)
    avg_temp = latest_df["temperature"].mean()

    with kpi1:
        st.metric("Active Shipments", f"{active_count}", delta=None)
    with kpi2:
        st.metric("On Schedule", f"{on_schedule_count}/{len(latest_df)}",
                  delta=f"{on_schedule_count/len(latest_df)*100:.0f}%")
    with kpi3:
        st.metric("Active Alerts", f"{alert_count}",
                  delta=f"{alert_count} issues" if alert_count > 0 else "All clear",
                  delta_color="inverse" if alert_count > 0 else "normal")
    with kpi4:
        st.metric("Avg Temperature", f"{avg_temp:.1f}°C",
                  delta=f"{'⚠ Above' if avg_temp > TEMP_WARNING_THRESHOLD else '✓ Normal'}")

    st.divider()


# ═══════════════════════════════════════════════════════════════════════════
# SECTION 1: LIVE TRACKING MAP
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="section-header">
    <h3>🗺️ Live Tracking Map</h3>
</div>
""", unsafe_allow_html=True)

if not latest_df.empty:
    # Create Folium map
    m = folium.Map(
        location=[MAP_CENTER_LAT, MAP_CENTER_LNG],
        zoom_start=MAP_ZOOM,
        tiles="CartoDB dark_matter",
    )

    # Draw route lines and place markers
    for _, row in latest_df.iterrows():
        shipment_id = row["shipment_id"]
        route_info = ROUTES.get(shipment_id, {})
        status = row["status"]

        # Route line (semi-transparent)
        if route_info.get("waypoints"):
            folium.PolyLine(
                locations=route_info["waypoints"],
                color=STATUS_COLORS.get(status, "#adb5bd"),
                weight=2.5,
                opacity=0.4,
                dash_array="8 6",
            ).add_to(m)

        # Marker color based on status
        marker_color = {
            "on_schedule": "green",
            "warning": "orange",
            "delayed": "red",
            "alert": "red",
            "delivered": "blue",
        }.get(status, "gray")

        icon_name = {
            "on_schedule": "truck",
            "warning": "exclamation-triangle",
            "delayed": "clock-o",
            "alert": "thermometer-full",
            "delivered": "check-circle",
        }.get(status, "truck")

        # Popup content
        popup_html = f"""
        <div style="font-family: Inter, sans-serif; min-width: 220px; padding: 4px;">
            <h4 style="margin:0 0 8px 0; color: #2c3e50; font-size: 14px;">
                📦 {shipment_id}
            </h4>
            <table style="font-size: 12px; width: 100%;">
                <tr><td style="color: #7f8c8d;">Route</td>
                    <td style="font-weight: 600;">{route_info.get('name', 'N/A')}</td></tr>
                <tr><td style="color: #7f8c8d;">Cargo</td>
                    <td>{route_info.get('cargo', 'N/A')}</td></tr>
                <tr><td style="color: #7f8c8d;">Temp</td>
                    <td style="color: {'#e74c3c' if row['temperature'] >= TEMP_WARNING_THRESHOLD else '#27ae60'}; font-weight: 600;">
                        {row['temperature']}°C</td></tr>
                <tr><td style="color: #7f8c8d;">Status</td>
                    <td><span style="background: {STATUS_COLORS.get(status, '#adb5bd')}22; color: {STATUS_COLORS.get(status, '#adb5bd')}; padding: 2px 8px; border-radius: 10px; font-weight: 600; font-size: 11px;">
                        {status.upper().replace('_', ' ')}</span></td></tr>
            </table>
        </div>
        """

        folium.Marker(
            location=[row["latitude"], row["longitude"]],
            popup=folium.Popup(popup_html, max_width=280),
            tooltip=f"{shipment_id} | {row['temperature']}°C | {status.upper()}",
            icon=folium.Icon(color=marker_color, icon=icon_name, prefix="fa"),
        ).add_to(m)

        # Origin and destination markers (small circles)
        if route_info.get("waypoints"):
            # Origin
            folium.CircleMarker(
                location=route_info["waypoints"][0],
                radius=5, color="#4cc9f0", fill=True, fill_opacity=0.8,
                tooltip=f"Origin: {route_info.get('origin', '')}",
            ).add_to(m)
            # Destination
            folium.CircleMarker(
                location=route_info["waypoints"][-1],
                radius=5, color="#e74c3c", fill=True, fill_opacity=0.8,
                tooltip=f"Destination: {route_info.get('destination', '')}",
            ).add_to(m)

    # Render map
    st_folium(m, width=None, height=480, use_container_width=True)
else:
    st.info("No shipment data yet. Click **▶ Start** in the sidebar to begin simulation.")


st.divider()


# ═══════════════════════════════════════════════════════════════════════════
# SECTION 2: SHIPMENT STATUS TABLE + ALERTS
# ═══════════════════════════════════════════════════════════════════════════
table_col, alert_col = st.columns([3, 2])

with table_col:
    st.markdown("""
    <div class="section-header">
        <h3>📋 Shipment Status Board</h3>
    </div>
    """, unsafe_allow_html=True)

    if not latest_df.empty:
        # Build display DataFrame for st.dataframe
        display_data = []
        for _, row in latest_df.iterrows():
            route_info = ROUTES.get(row["shipment_id"], {})
            status = row["status"]
            status_display = status.replace("_", " ").upper()

            # Status emoji prefix
            status_emoji = {
                "on_schedule": "🟢", "warning": "🟡",
                "delayed": "🔴", "alert": "🔴", "delivered": "🔵",
            }.get(status, "⚪")

            # Temperature emoji
            temp = row["temperature"]
            if temp >= TEMP_CRITICAL_THRESHOLD:
                temp_display = f"🔴 {temp}°C"
            elif temp >= TEMP_WARNING_THRESHOLD:
                temp_display = f"🟡 {temp}°C"
            else:
                temp_display = f"🟢 {temp}°C"

            display_data.append({
                "Shipment": row["shipment_id"],
                "Route": route_info.get("name", "N/A"),
                "Cargo": route_info.get("cargo", "N/A"),
                "Temperature": temp_display,
                "Status": f"{status_emoji} {status_display}",
                "Last Update": str(row["timestamp"])[:19],
            })

        display_df = pd.DataFrame(display_data)
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=250,
        )
    else:
        st.info("No shipment data available.")

with alert_col:
    alert_badge = f'<span class="badge">{len(alerts)} active</span>' if alerts else ""
    st.markdown(f"""
    <div class="section-header">
        <h3>🚨 Alert Center</h3>
        {alert_badge}
    </div>
    """, unsafe_allow_html=True)

    if alerts:
        for alert in alerts:
            css_class = "alert-critical" if alert["severity"] == "CRITICAL" else "alert-warning"
            st.markdown(f"""
            <div class="alert-card {css_class}">
                <strong>{alert['icon']} [{alert['severity']}]</strong> {alert['shipment_id']}<br/>
                {alert['message']}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align: center; padding: 40px 20px; color: #6c757d;">
            <div style="font-size: 2.5rem; margin-bottom: 10px;">✅</div>
            <div style="font-size: 1rem;">All systems normal</div>
            <div style="font-size: 0.85rem; color: #495057;">No active alerts</div>
        </div>
        """, unsafe_allow_html=True)


st.divider()


# ═══════════════════════════════════════════════════════════════════════════
# SECTION 3: GEN AI COMMAND CENTER
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="section-header">
    <h3>🤖 AI Operations Assistant</h3>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="genai-container">
    <p style="color: #8ecae6; margin: 0 0 8px 0; font-size: 0.9rem;">
        Ask natural language questions about your shipments. Powered by Gemini AI.
    </p>
</div>
""", unsafe_allow_html=True)

# Quick action buttons — directly trigger AI query on click
qa_col1, qa_col2, qa_col3 = st.columns(3)
with qa_col1:
    if st.button("🚛 Which shipments are delayed?", use_container_width=True):
        st.session_state.ai_run_query = "Which shipments are delayed and by how much?"
        st.rerun()
with qa_col2:
    if st.button("⚠️ Summarize current risks", use_container_width=True):
        st.session_state.ai_run_query = "Summarize all current operational risks"
        st.rerun()
with qa_col3:
    if st.button("🌡️ Any temperature issues?", use_container_width=True):
        st.session_state.ai_run_query = "Are there any temperature threshold breaches?"
        st.rerun()

# Text input for custom queries
user_query = st.text_input(
    "Ask about your shipments",
    placeholder="e.g., 'Which shipment is at risk?' or 'What's the status of SHP-003?'",
    key="ai_input",
    label_visibility="collapsed",
)

if user_query and st.button("🔍 Analyze", type="primary"):
    st.session_state.ai_run_query = user_query
    st.rerun()

# Execute AI query (triggered by quick-action buttons OR Analyze button)
if st.session_state.get("ai_run_query"):
    query_to_run = st.session_state.ai_run_query
    del st.session_state.ai_run_query

    # Auto-pause simulation so the response stays visible
    if st.session_state.simulation_running:
        st.session_state.simulation_running = False
        st.session_state.ai_paused_simulation = True

    with st.spinner("🤖 Analyzing shipment data with AI..."):
        try:
            if latest_df.empty:
                st.session_state.ai_last_response = "⚠️ No shipment data to analyze. Start the simulation first."
                st.session_state.ai_last_query = query_to_run
            else:
                response = query_shipments(query_to_run, latest_df, alerts)
                st.session_state.ai_last_response = response
                st.session_state.ai_last_query = query_to_run
        except ValueError as ve:
            st.session_state.ai_last_response = f"⚠️ Configuration error: {ve}"
            st.session_state.ai_last_query = query_to_run
        except Exception as e:
            st.session_state.ai_last_response = f"❌ AI analysis failed: {e}"
            st.session_state.ai_last_query = query_to_run
    st.rerun()

# Display persisted AI response (survives auto-refresh)
if st.session_state.get("ai_last_response"):
    st.markdown(f"""
    <div style="font-size: 0.8rem; color: #6c757d; margin-bottom: 6px;">
        📝 Query: <em>{st.session_state.get('ai_last_query', '')}</em>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"""
    <div class="genai-response">
        {st.session_state.ai_last_response}
    </div>
    """, unsafe_allow_html=True)

    # Show resume button if simulation was auto-paused
    ai_col1, ai_col2 = st.columns([1, 4])
    with ai_col1:
        if st.session_state.get("ai_paused_simulation"):
            if st.button("▶ Resume Simulation", type="primary"):
                st.session_state.simulation_running = True
                st.session_state.ai_paused_simulation = False
                st.session_state.ai_last_response = None
                st.session_state.ai_last_query = None
                st.rerun()
    with ai_col2:
        if st.button("🗑️ Clear Response"):
            st.session_state.ai_last_response = None
            st.session_state.ai_last_query = None
            st.session_state.ai_paused_simulation = False
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════
# AUTO-REFRESH
# ═══════════════════════════════════════════════════════════════════════════
if st.session_state.simulation_running:
    time.sleep(refresh_interval)
    st.rerun()

