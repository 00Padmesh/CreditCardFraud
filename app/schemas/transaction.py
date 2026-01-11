from pydantic import BaseModel
from typing import List

class TransactionRequest(BaseModel):
    user_id: str
    time: float
    amount: float
    v_features: List[float]

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_42",
                "time": 100.0,
                "amount": 250.0,
                "v_features": [0.5] * 28
            }
        }
