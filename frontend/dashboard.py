import streamlit as st
import redis
import json
import pandas as pd
import time
from datetime import datetime

# Redis connection
redis_client = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

st.set_page_config(page_title="Credit card fraud Dashboard", layout="wide")
st.title("🛡️ Credit card fraud – Live Fraud Monitor")
st.caption("Real-time fraud decisions (Kafka + Redis + ML)")

# Fetch recent fraud decisions
records = redis_client.lrange("fraud:latest", 0, 49)

data = []
for r in records:
    obj = json.loads(r)
    obj["timestamp"] = datetime.fromtimestamp(obj["timestamp"]).strftime("%H:%M:%S")
    data.append(obj)

if not data:
    st.info("Waiting for transactions...")
else:
    df = pd.DataFrame(data)

    # Metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Total", len(df))
    col2.metric("Flagged", (df["status"] == "FLAGGED").sum())
    col3.metric("Approved", (df["status"] == "APPROVED").sum())

    st.divider()

    # Highlight FLAGGED rows
    def highlight(row):
        if row.status == "FLAGGED":
            return ["background-color: #ffcccc"] * len(row)
        return [""] * len(row)

    st.dataframe(
        df.style.apply(highlight, axis=1),
        use_container_width=True,
        height=500
    )

# Auto-refresh every 2 seconds
time.sleep(2)
st.rerun()
