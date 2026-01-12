# 🛡️ Real-Time Credit Card Fraud Detection System

This project is a real-time fraud detection system that simulates how banks detect suspicious credit card transactions using a combination of **rule-based checks**, **machine learning**, and **event-driven architecture**.

The system processes live transaction events, evaluates fraud risk asynchronously, and visualizes decisions on a real-time monitoring dashboard.

---

## 🚀 Key Features

* **Real-time transaction processing** using an event-driven architecture.
* **Hybrid fraud detection** combining deterministic rules and ML-based risk scoring.
* **Stateful fraud rules** (e.g., high transaction velocity detection) using **Redis**.
* **Machine learning inference** using an **XGBoost** classifier.
* **Live monitoring dashboard** to observe fraud decisions in real time.

---

## 🧠 How the System Works (High Level)

1.  Transactions are sent to a **REST API**.
2.  The API publishes transactions to **Kafka**.
3.  A **fraud consumer** reads transactions asynchronously.
4.  Fraud is evaluated using:
    * **Redis-based behavioral rules**
    * **An ML model** that assigns a fraud risk score
5.  Final decisions are stored in **Redis**.
6.  A **Streamlit dashboard** displays live fraud decisions.

---

## 🏗️ System Architecture

```mermaid
graph TD;
    Client -->|HTTP POST| FastAPI;
    FastAPI -->|Publish| Kafka;
    Kafka -->|Consume| FraudConsumer;
    FraudConsumer -->|Read/Write State| Redis;
    FraudConsumer -->|Inference| ML_Model;
    FraudConsumer -->|Store Decision| Redis;
    Streamlit -->|Read Decisions| Redis;```

🔍 Fraud Detection Logic
A transaction is FLAGGED if:

The user performs more than 5 transactions within 60 seconds (velocity rule), OR

The ML model assigns a high fraud probability.

Otherwise, the transaction is APPROVED. Rules take priority over ML to ensure safety and explainability.

🤖 Machine Learning Layer
Model: XGBoost Classifier

Training Data: Trained on historical credit card transaction data.

Input features:

Transaction time

Transaction amount

Anonymized behavioral features (V1–V28)

Output: Probability of fraud (risk score).

The ML model provides probabilistic insight, while rules handle known fraud patterns.

📊 Live Dashboard
The Streamlit dashboard provides:

Real-time transaction updates

Fraud decision status (Approved / Flagged)

Risk scores

Visual monitoring for system behavior

🧰 Tech Stack
Backend: Python, FastAPI

Streaming: Apache Kafka

State Management: Redis

Machine Learning: XGBoost, scikit-learn

Dashboard: Streamlit

Infrastructure: Docker, Docker Compose

▶️ Running the Project Locally
1️⃣ Start Infrastructure (Kafka + Redis)
Bash

docker compose up -d
2️⃣ Start the API
Bash

uvicorn app.main:app --reload
3️⃣ Start the Fraud Consumer
Bash

python -m app.services.fraud_consumer
4️⃣ Start the Dashboard
Bash

streamlit run frontend/dashboard.py
5️⃣ Send Test Transactions (PowerShell)
PowerShell

1..7 | ForEach-Object {
  Invoke-RestMethod `
    -Uri [http://127.0.0.1:8000/analyze](http://127.0.0.1:8000/analyze) `
    -Method POST `
    -ContentType "application/json" `
    -Body '{
      "user_id": "user_42",
      "time": 100,
      "amount": 50,
      "v_features": [0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5]
    }'
}
🧪 Dataset
Trained using the Credit Card Fraud Detection dataset (Kaggle).

Note: Dataset is not included in the repository due to size and licensing constraints.

🎯 Why This Project Matters
This project demonstrates:

Event-driven system design

Real-time data processing

Stateful rule evaluation

ML model deployment in a production-like pipeline

Observability through live dashboards

It mirrors how real financial institutions design fraud detection systems.

📌 Future Improvements
[ ] Additional fraud rules (geo-location, device mismatch)

[ ] Configurable thresholds

[ ] SHAP-based model explainability

[ ] Alerting and logging integrations

[ ] Persistent Kafka and Redis volumes
