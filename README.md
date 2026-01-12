# 🛡️ Real-Time Credit Card Fraud Detection System

A production-style **real-time credit card fraud detection system** that simulates how financial institutions detect suspicious transactions using a combination of **rule-based checks**, **machine learning**, and **event-driven architecture**.

The system processes live transaction events asynchronously, evaluates fraud risk, and visualizes decisions on a real-time monitoring dashboard.

---

## 🚀 Key Features

* **Real-time transaction processing** using an event-driven architecture
* **Hybrid fraud detection** combining deterministic rules and ML-based risk scoring
* **Stateful fraud rules** (e.g., transaction velocity detection) using **Redis**
* **Machine learning inference** with an **XGBoost** classifier
* **Live monitoring dashboard** for real-time observability

---

## 🧠 How the System Works (High-Level Flow)

1. Client sends a transaction to a **REST API**
2. API publishes the transaction event to **Kafka**
3. A **fraud consumer** processes events asynchronously
4. Fraud evaluation is performed using:

   * **Redis-based behavioral rules**
   * **ML model inference** (risk score)
5. Final fraud decision is stored in **Redis**
6. A **Streamlit dashboard** displays live decisions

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
    Streamlit -->|Read Decisions| Redis;
```

---

## 🔍 Fraud Detection Logic

A transaction is **FLAGGED** if **any** of the following conditions are met:

* More than **5 transactions within 60 seconds** (velocity-based rule)
* The **ML model predicts a high fraud probability**

Otherwise, the transaction is **APPROVED**.

> **Rule-based checks take priority over ML predictions** to ensure safety, interpretability, and deterministic behavior.

---

## 🤖 Machine Learning Layer

* **Model:** XGBoost Classifier
* **Training Data:** Historical credit card transaction dataset

### Input Features

* Transaction timestamp
* Transaction amount
* Anonymized behavioral features (`V1`–`V28`)

### Output

* Fraud probability (risk score)

The ML model provides probabilistic insights, while rules handle well-known and high-confidence fraud patterns.

---

## 📊 Live Dashboard

The **Streamlit dashboard** enables:

* Real-time transaction updates
* Fraud decision status (**Approved / Flagged**)
* ML risk scores
* Continuous system monitoring

---

## 🧰 Tech Stack

| Layer            | Technology             |
| ---------------- | ---------------------- |
| Backend          | Python, FastAPI        |
| Streaming        | Apache Kafka           |
| State Management | Redis                  |
| Machine Learning | XGBoost, scikit-learn  |
| Dashboard        | Streamlit              |
| Infrastructure   | Docker, Docker Compose |

---

## ▶️ Running the Project Locally

### 1️⃣ Start Infrastructure (Kafka + Redis)

```bash
docker compose up -d
```

### 2️⃣ Start the API

```bash
uvicorn app.main:app --reload
```

### 3️⃣ Start the Fraud Consumer

```bash
python -m app.services.fraud_consumer
```

### 4️⃣ Start the Dashboard

```bash
streamlit run frontend/dashboard.py
```

### 5️⃣ Send Test Transactions (PowerShell)

```powershell
1..7 | ForEach-Object {
  Invoke-RestMethod `
    -Uri http://127.0.0.1:8000/analyze `
    -Method POST `
    -ContentType "application/json" `
    -Body '{
      "user_id": "user_42",
      "time": 100,
      "amount": 50,
      "v_features": [0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5]
    }'
}
```

---

## 🧪 Dataset

* **Source:** Credit Card Fraud Detection Dataset (Kaggle)
* **Note:** Dataset is **not included** in this repository due to size and licensing constraints

---

## 🎯 Why This Project Matters

This project demonstrates:

* Event-driven system design
* Real-time data streaming and processing
* Stateful fraud detection rules
* ML model deployment in a production-like pipeline
* Observability through live dashboards

It closely mirrors how **real-world financial institutions** design and deploy fraud detection systems.

---

## 📌 Future Improvements

* [ ] Additional fraud rules (geo-location, device fingerprinting)
* [ ] Configurable rule thresholds
* [ ] SHAP-based model explainability
* [ ] Alerting and logging integrations
* [ ] Persistent Kafka and Redis volumes

---

## 📄 License

This project is intended for **educational and demonstration purposes**.
