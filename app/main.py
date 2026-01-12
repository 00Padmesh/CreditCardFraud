from fastapi import FastAPI, HTTPException
from app.schemas.transaction import TransactionRequest
from app.services.kafka_producer import publish_transaction
import uvicorn

app = FastAPI(title="Credit card Fraud Detection System")

@app.get("/")
def home():
    return {
        "message": "Credit card API is running",
        "mode": "event-driven"
    }

@app.post("/analyze")
def analyze_transaction(tx: TransactionRequest):
    try:
        # Basic validation (schema already does most of this)
        if len(tx.v_features) != 28:
            raise HTTPException(
                status_code=400,
                detail="Invalid data: Expected 28 'V' features."
            )

        # Publish to Kafka (NON-BLOCKING)
        publish_transaction(tx.dict())

        return {
            "status": "RECEIVED",
            "message": "Transaction accepted for fraud evaluation"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
