
import streamlit as st
import psutil
import pandas as pd
import plotly.express as px
from streamlit_autorefresh import st_autorefresh
from sklearn.ensemble import IsolationForest
from datetime import datetime
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="AI DevOps Monitor",
    page_icon="🤖",
    layout="wide"
)

# Auto refresh every 5 seconds
st_autorefresh(interval=5000, key="dashboard_refresh")

# Project paths
DATA_FILE = Path("data/metrics.csv")
DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

# Collect system metrics
cpu = psutil.cpu_percent(interval=1)
ram = psutil.virtual_memory().percent
disk = psutil.disk_usage("/").percent

network = psutil.net_io_counters()
sent = network.bytes_sent / (1024 * 1024)
received = network.bytes_recv / (1024 * 1024)

# Save metrics
new_data = pd.DataFrame([{
    "timestamp": datetime.now(),
    "cpu_percent": cpu,
    "ram_percent": ram,
    "disk_percent": disk,
    "network_sent_mb": sent,
    "network_received_mb": received
}])

if DATA_FILE.exists():
    history = pd.read_csv(DATA_FILE)
    history = pd.concat([history, new_data], ignore_index=True)
else:
    history = new_data

history.to_csv(DATA_FILE, index=False)

# Dashboard heading
st.title("🤖 AI DevOps Monitoring Dashboard")
st.caption("Real-time system monitoring with AI anomaly detection")

# System Overview
st.header("System Overview")

c1, c2, c3 = st.columns(3)
c1.metric("CPU Usage", f"{cpu:.1f}%")
c2.metric("RAM Usage", f"{ram:.1f}%")
c3.metric("Disk Usage", f"{disk:.1f}%")

# Network Monitoring
st.header("Network Monitoring")

n1, n2 = st.columns(2)
n1.metric("Data Sent", f"{sent:.2f} MB")
n2.metric("Data Received", f"{received:.2f} MB")

# System Alerts
st.header("System Alerts")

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

# Performance History
st.header("Performance History")

st.subheader("CPU, RAM and Disk Usage")

fig = px.line(
    history.tail(100),
    x="timestamp",
    y=["cpu_percent", "ram_percent", "disk_percent"],
    markers=True,
    template="plotly_dark"
)

fig.update_layout(hovermode="x unified")
st.plotly_chart(fig, use_container_width=True)

# AI Anomaly Detection
st.header("🤖 AI Anomaly Detection")

features = ["cpu_percent", "ram_percent", "disk_percent"]

if len(history) >= 20:
    model = IsolationForest(
        contamination=0.05,
        random_state=42
    )

    model.fit(history[features])

    history["anomaly"] = model.predict(history[features])

    latest_status = history["anomaly"].iloc[-1]

    if latest_status == -1:
        st.error("⚠️ AI Anomaly Detected!")
    else:
        st.success("✅ AI Analysis: All systems normal")

    st.subheader("Recent AI Analysis")
    st.dataframe(
        history[["timestamp"] + features + ["anomaly"]].tail(10),
        use_container_width=True
    )
else:
    st.info(
        f"Collecting data for AI analysis: "
        f"{len(history)}/20 records"
    )

st.caption("Metrics are collected from the WSL environment.")
