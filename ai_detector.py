
import pandas as pd
from sklearn.ensemble import IsolationForest
from pathlib import Path

# Load collected system metrics
file_path = Path("data/metrics.csv")

if not file_path.exists():
    print("No metrics data found.")
    raise SystemExit

data = pd.read_csv(file_path)

features = [
    "cpu_percent",
    "ram_percent",
    "disk_percent"
]

# Check available data
if len(data) < 20:
    print("Collect at least 20 metric records first.")
    raise SystemExit

# Train Isolation Forest model
model = IsolationForest(
    contamination=0.05,
    random_state=42
)

model.fit(data[features])

# Predict anomalies
data["anomaly"] = model.predict(data[features])

# Display results
print("\nAI Anomaly Detection Results")
print("----------------------------")

for _, row in data.tail(10).iterrows():
    if row["anomaly"] == -1:
        print("ANOMALY DETECTED:", row[features].to_dict())
    else:
        print("Normal:", row[features].to_dict())
