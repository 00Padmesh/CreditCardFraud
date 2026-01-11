import joblib
import pandas as pd
import numpy as np
import os
import xgboost as xgb

class FraudEngine:
    def __init__(self):
        # 1. Load the Model
        # We need to find the .pkl file relative to this script
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        model_path = os.path.join(base_dir, "model_training", "artifacts", "fraud_xgboost.pkl")
        
        print(f"Loading model from: {model_path}")
        if not os.path.exists(model_path):
            raise FileNotFoundError("Model file not found! Did you run train_model.py?")
            
        self.model = joblib.load(model_path)
        
        # 2. Define Hard Rules (The "Bouncer")
        self.MAX_AMOUNT = 20000  # $20,000 limit
    
    # ... (Keep imports and __init__ exactly the same) ...

    def predict(self, time: float, amount: float, v_features: list):
        # LAYER 1: HARD RULES (Speed)
        if amount > self.MAX_AMOUNT:
            return {
                "status": "BLOCKED",
                "risk_score": 1.0,
                "reason": "Rule Violation: Transaction amount exceeds global limit ($20k)"
            }

        # LAYER 2: AI MODEL (Precision)
        features = [time] + v_features + [amount]
        cols = ['Time'] + [f'V{i}' for i in range(1, 29)] + ['Amount']
        input_df = pd.DataFrame([features], columns=cols)

        # Get Prediction
        probability = self.model.predict_proba(input_df)[0][1] 
        
        if probability > 0.8: # Threshold for fraud
            # --- NEW: EXPLAINABILITY LAYER ---
            # We want to know which columns contributed most to this high score.
            # XGBoost has a built-in feature importance method, but SHAP is better.
            # For speed in this demo, we will use the model's native "booster" contribution.
            
            # Get the contribution of each feature to the final score
            # (This logic mimics SHAP but is faster for real-time APIs)
            contribs = self.model.get_booster().predict(
                import_xgboost_data(input_df), pred_contribs=True
            )
            
            # The last value is the bias, so exclude it
            feature_contribs = contribs[0][:-1]
            
            # Pair feature names with their impact scores
            impact_map = dict(zip(cols, feature_contribs))
            
            # Sort by highest impact (positive values push towards Fraud)
            top_factors = sorted(impact_map.items(), key=lambda x: x[1], reverse=True)[:2]
            
            # Format the reason string
            reason_str = f"Unusual behavior in {top_factors[0][0]} and {top_factors[1][0]}"
            
            return {
                "status": "FLAGGED",
                "risk_score": float(probability),
                "reason": f"AI Alert: {reason_str}"
            }
        
        return {
            "status": "APPROVED",
            "risk_score": float(probability),
            "reason": "Transaction looks safe"
        }

# Helper needed for the "pred_contribs" trick to work with the Sklearn Wrapper
def import_xgboost_data(df):
    import xgboost as xgb
    return xgb.DMatrix(df)

# Create a global instance
engine = FraudEngine()