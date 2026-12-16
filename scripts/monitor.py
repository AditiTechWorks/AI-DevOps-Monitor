import psutil
from datetime import datetime
import csv
import os

# Collect system information
cpu = psutil.cpu_percent(interval=1)
memory = psutil.virtual_memory()
disk = psutil.disk_usage("/")

# CPU alert
if cpu > 80:
    cpu_status = "HIGH CPU ALERT"
else:
    cpu_status = "CPU NORMAL"

# RAM alert
if memory.percent > 80:
    ram_status = "HIGH RAM ALERT"
else:
    ram_status = "RAM NORMAL"

# Disk alert
if disk.percent > 80:
    disk_status = "HIGH DISK ALERT"
else:
    disk_status = "DISK NORMAL"

# Display monitoring report
print("===== AI DEVOPS MONITOR =====")
print("CPU Usage:", cpu, "%")
print("RAM Usage:", memory.percent, "%")
print("Disk Usage:", disk.percent, "%")

print(cpu_status)
print(ram_status)
print(disk_status)

# Save monitoring results
with open("logs/system_monitor.log", "a") as file:
    file.write(
        f"{datetime.now()} | "
        f"CPU: {cpu}% | RAM: {memory.percent}% | "
        f"DISK: {disk.percent}% | "
        f"{cpu_status} | {ram_status} | {disk_status}\n"
    )

print("Monitoring report saved!")
# Save metrics to CSV
file_exists = os.path.exists("data/metrics.csv")

with open("data/metrics.csv", "a", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        datetime.now(),
        cpu,
        memory.percent,
        disk.percent
    ])

print("Metrics saved to CSV!")
