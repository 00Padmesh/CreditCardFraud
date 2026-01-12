from kafka import KafkaConsumer
import json
import time

from app.services.redis_client import redis_client
from app.services.fraud_engine import engine


consumer = KafkaConsumer(
    "transactions",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="creditcard-fraud-consumer",
    value_deserializer=lambda v: json.loads(v.decode("utf-8")),
)

print("🚀 creditcard Fraud Consumer started. Waiting for transactions...")


def check_velocity(user_id: str) -> bool:
    key = f"user:{user_id}:tx_times"

    now = time.time()
    window_start = now - 60

    redis_client.zadd(key, {str(now): now})
    redis_client.zremrangebyscore(key, 0, window_start)

    tx_count = redis_client.zcard(key)
    redis_client.expire(key, 120)

    print(f"🧮 Velocity count for {user_id}: {tx_count}")

    return tx_count > 5


for message in consumer:
    tx = message.value

    try:
        print("\n📥 Received transaction:")
        print(tx)

        user_id = tx["user_id"]

        # --- VELOCITY RULE ---
        velocity_flag = check_velocity(user_id)

        if velocity_flag:
            print("⚠️ Velocity rule triggered!")

        # --- ML PREDICTION ---
        result = engine.predict(
            time=tx["time"],
            amount=tx["amount"],
            v_features=tx["v_features"]
        )

        # --- RULE OVERRIDE ---
        if velocity_flag and result["status"] == "APPROVED":
            result["status"] = "FLAGGED"
            result["reason"] = "High transaction velocity detected"

        # --- STORE FOR STREAMLIT DASHBOARD ---
        dashboard_key = "fraud:latest"

        record = {
            "user_id": user_id,
            "status": result["status"],
            "risk_score": result["risk_score"],
            "reason": result["reason"],
            "amount": tx["amount"],
            "timestamp": time.time()
        }

        redis_client.lpush(dashboard_key, json.dumps(record))
        redis_client.ltrim(dashboard_key, 0, 99)

        print("🛡️ Fraud Decision:")
        print(result)

    except Exception as e:
        print("❌ Error processing transaction:", str(e))

    time.sleep(0.1)
