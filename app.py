
import streamlit as st
import psutil
import pandas as pd
import plotly.express as px
from streamlit_autorefresh import st_autorefresh
from sklearn.ensemble import IsolationForest
from datetime import datetime
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI DevOps Monitor",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #0b1120;
    color: #CBD5E1;
    font-family: 'Inter', sans-serif;
}

/* Main headings */
h1 {
    color: #F8FAFC !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #38BDF8 !important;
    font-weight: 700 !important;
}

p, label {
    color: #CBD5E1;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263449;
    font-family: 'Inter', sans-serif;
}

/* Sidebar text */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #E2E8F0 !important;
    font-family: 'Inter', sans-serif !important;
}

/* Navigation heading */
[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    color: #38BDF8 !important;
    font-weight: 700 !important;
}

/* Navigation options */
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label {
    color: #E2E8F0 !important;
    font-weight: 600 !important;
}

/* Sidebar captions */
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #94A3B8 !important;
}

/* Metric cards */
.metric-card {
    background: linear-gradient(135deg, #17243a, #111827);
    border: 1px solid #263a56;
    border-radius: 14px;
    padding: 20px;
    min-height: 125px;
}

.metric-label {
    color: #94A3B8;
    font-size: 14px;
}

.metric-value {
    color: #F8FAFC;
    font-size: 30px;
    font-weight: 800;
    margin-top: 8px;
}

.metric-note {
    color: #38BDF8;
    font-size: 12px;
    margin-top: 5px;
}

div[data-testid="stMetric"] {
    background: #17243a;
    border: 1px solid #263a56;
    padding: 15px;
    border-radius: 12px;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
</style>

""", unsafe_allow_html=True)

# ---------------- AUTO REFRESH ----------------
st_autorefresh(interval=5000, key="refresh")

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("# 🤖 AI DevOps")
    st.caption("SYSTEM MONITORING PLATFORM")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        ["Overview", "Performance", "AI Detection", "System Alerts"]
    )

    st.divider()
    st.markdown("### System Status")
    st.success("Monitoring Active")
    st.caption("Refresh interval: 5 seconds")

# ---------------- DATA COLLECTION ----------------
DATA_FILE = Path("data/metrics.csv")
DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

cpu = psutil.cpu_percent(interval=1)
ram = psutil.virtual_memory().percent
disk = psutil.disk_usage("/").percent

network = psutil.net_io_counters()
sent = network.bytes_sent / (1024 * 1024)
received = network.bytes_recv / (1024 * 1024)

new_data = pd.DataFrame([{
    "timestamp": datetime.now(),
    "cpu_percent": cpu,
    "ram_percent": ram,
    "disk_percent": disk,
    "network_sent_mb": sent,
    "network_received_mb": received
}])

if DATA_FILE.exists() and DATA_FILE.stat().st_size > 0:
    history = pd.read_csv(DATA_FILE)
    history = pd.concat([history, new_data], ignore_index=True)
else:
    history = new_data

history["timestamp"] = pd.to_datetime(
    history["timestamp"], errors="coerce"
)

history = history.dropna(subset=["timestamp"])
history.to_csv(DATA_FILE, index=False)

# ---------------- HEADER ----------------
st.markdown(
    '<div class="main-title">🤖 AI DevOps Monitoring Dashboard</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Real-time infrastructure monitoring | AI-powered anomaly detection</div>',
    unsafe_allow_html=True
)

st.divider()

# ---------------- METRIC CARDS ----------------
def metric_card(label, value, note):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------------- OVERVIEW PAGE ----------------
if page == "Overview":

    st.markdown("### 📊 System Overview")

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card("CPU USAGE", f"{cpu:.1f}%", "Processor utilization")

    with c2:
        metric_card("RAM USAGE", f"{ram:.1f}%", "Memory utilization")

    with c3:
        metric_card("DISK USAGE", f"{disk:.1f}%", "Storage utilization")

    st.markdown("### 🌐 Network Monitoring")

    n1, n2 = st.columns(2)

    with n1:
        metric_card("DATA SENT", f"{sent:.2f} MB", "Total network sent")

    with n2:
        metric_card("DATA RECEIVED", f"{received:.2f} MB", "Total network received")

    st.markdown("### 📈 Performance History")

    chart_data = history.tail(100)

    fig = px.line(
        chart_data,
        x="timestamp",
        y=["cpu_percent", "ram_percent", "disk_percent"],
        template="plotly_dark",
        markers=True,
        labels={"value": "Usage (%)", "timestamp": "Time", "variable": "Metric"}
    )

    fig.update_layout(
        paper_bgcolor="#0b1120",
        plot_bgcolor="#111827",
        font_color="#e2e8f0",
        hovermode="x unified",
        legend_title="System Metrics"
    )

    st.plotly_chart(fig, width="stretch")

    st.markdown("### 🧠 AI Status")

    if len(history) >= 20:
        st.success("AI monitoring is ready.")
    else:
        st.info(f"Collecting data: {len(history)}/20 records")

# ---------------- PERFORMANCE PAGE ----------------
elif page == "Performance":

    st.markdown("### 📈 Performance Analytics")

    fig = px.line(
        history.tail(100),
        x="timestamp",
        y=["cpu_percent", "ram_percent", "disk_percent"],
        template="plotly_dark",
        markers=True
    )

    fig.update_layout(
        paper_bgcolor="#0b1120",
        plot_bgcolor="#111827",
        font_color="#e2e8f0",
        hovermode="x unified"
    )

    st.plotly_chart(fig, width="stretch")

    st.markdown("### Recent Metrics")
    display_data = history.tail(20).copy()
    display_data["timestamp"] = display_data["timestamp"].astype(str)
    st.dataframe(display_data, width="stretch", hide_index=True)

# ---------------- AI DETECTION PAGE ----------------
elif page == "AI Detection":

    st.markdown("### 🧠 AI Anomaly Detection")
    features = ["cpu_percent", "ram_percent", "disk_percent"]

    if len(history) >= 20:
        model = IsolationForest(
            contamination=0.05,
            random_state=42
        )

        model.fit(history[features])
        history["anomaly"] = model.predict(history[features])

        latest = history["anomaly"].iloc[-1]

        if latest == -1:
            st.error("⚠️ AI Anomaly Detected!")
        else:
            st.success("✅ AI Analysis: All systems normal")

        st.markdown("### Recent AI Results")
        ai_data = history[["timestamp"] + features + ["anomaly"]].tail(10).copy()
        ai_data["timestamp"] = ai_data["timestamp"].astype(str)
        st.dataframe(ai_data, width="stretch", hide_index=True)

    else:
        st.info(f"AI needs at least 20 records. Current records: {len(history)}/20")

# ---------------- ALERTS PAGE ----------------
elif page == "System Alerts":

    st.markdown("### 🚨 System Alerts")

    alerts = []

    if cpu > 80:
        alerts.append("High CPU usage detected")

    if ram > 80:
        alerts.append("High RAM usage detected")

    if disk > 80:
        alerts.append("High Disk usage detected")

    if alerts:
        for alert in alerts:
            st.error("⚠️ " + alert)
    else:
        st.success("✅ All threshold checks normal")

    st.markdown("### Current System Health")

    st.metric("CPU", f"{cpu:.1f}%")
    st.metric("RAM", f"{ram:.1f}%")
    st.metric("Disk", f"{disk:.1f}%")

# ---------------- FOOTER ----------------
st.divider()
st.caption("AI DevOps Monitor | Python • Streamlit • Plotly • Scikit-learn • Docker")
st.caption("Metrics collected from the container environment.")
