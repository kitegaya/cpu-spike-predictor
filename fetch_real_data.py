import requests
import pandas as pd
from datetime import datetime, timedelta, timezone
import numpy as np

PROM_URL = "http://localhost:9090"

def query_range(query, hours_back=24, step="60"):
    """Fetch metric from Prometheus over a time range."""
    end = datetime.now(timezone.utc).replace(tzinfo=None)  # timezone-aware but naive for compatibility
    start = end - timedelta(hours=hours_back)
    params = {
        "query": query,
        "start": start.isoformat() + "Z",
        "end": end.isoformat() + "Z",
        "step": step
    }
    resp = requests.get(f"{PROM_URL}/api/v1/query_range", params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if data["status"] != "success" or not data["data"]["result"]:
        return None
    values = data["data"]["result"][0]["values"]
    df = pd.DataFrame(values, columns=["timestamp", "value"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s")
    df["value"] = df["value"].astype(float)
    return df

# ------------------------------------------------------------
# 1. Get CPU idle counter and convert to usage percentage
# ------------------------------------------------------------
cpu_idle = query_range('node_cpu_seconds_total{mode="idle"}')
if cpu_idle is None:
    print("CPU metric not found. Is Prometheus and Node Exporter running?")
    exit(1)

cpu_idle = cpu_idle.sort_values("timestamp").reset_index(drop=True)
cpu_idle["delta"] = cpu_idle["value"].diff()
cpu_idle["delta_time"] = cpu_idle["timestamp"].diff().dt.total_seconds()
cpu_idle["cpu_pct"] = 100 - (cpu_idle["delta"] / cpu_idle["delta_time"] * 100)
cpu_idle = cpu_idle.dropna()
cpu = cpu_idle[["timestamp", "cpu_pct"]].copy()

# ------------------------------------------------------------
# 2. Get memory usage percentage
# ------------------------------------------------------------
mem_avail = query_range('node_memory_MemAvailable_bytes')
mem_total = query_range('node_memory_MemTotal_bytes')
if mem_avail is not None and mem_total is not None:
    mem = mem_avail.merge(mem_total, on="timestamp", suffixes=("_avail", "_total"))
    mem["ram_pct"] = (1 - (mem["value_avail"] / mem["value_total"])) * 100
    mem = mem[["timestamp", "ram_pct"]]
else:
    mem = None

# ------------------------------------------------------------
# 3. Merge CPU and memory, fill gaps, save
# ------------------------------------------------------------
df = cpu
if mem is not None:
    df = df.merge(mem, on="timestamp", how="outer")
df = df.sort_values("timestamp").reset_index(drop=True)

# Forward-fill any missing values (e.g., when scrape temporarily failed)
df = df.ffill()

# ------------------------------------------------------------
# 4. Write CSV
# ------------------------------------------------------------
df.to_csv("real_metrics.csv", index=False)
print(f"✅ Fetched {len(df)} rows of real metrics → real_metrics.csv")
print(df.head())
