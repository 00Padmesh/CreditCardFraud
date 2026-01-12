import pandas as pd
import requests
import time
import random
import os

# CONFIGURATION
API_URL = "http://127.0.0.1:8000/analyze"
DATA_PATH = "model_training/data/creditcard.csv"

def simulate():
    print("-------------------------------------------------")
    print("🚀  Credit card fraud detection Traffic Simulator Starting...")
    print("-------------------------------------------------")

    # 1. Load the dataset to get real transaction data
    if not os.path.exists(DATA_PATH):
        print("❌ Error: creditcard.csv not found.")
        return
    
    print("Loading transaction history...")
    df = pd.read_csv(DATA_PATH)
    
    # Get a mix of legit (Class 0) and fraud (Class 1) transactions
    # We'll pick 10 random legit and 5 random fraud rows to make sure we see both
    legit_sample = df[df['Class'] == 0].sample(10)
    fraud_sample = df[df['Class'] == 1].sample(5)
    
    # Combine and shuffle them so we don't know what's coming
    traffic = pd.concat([legit_sample, fraud_sample]).sample(frac=1).reset_index(drop=True)
    
    print(f"Loaded {len(traffic)} transactions to replay.")
    print("-------------------------------------------------\n")

    # 2. Loop through and send requests
    for index, row in traffic.iterrows():
        # Construct the payload (matching our Pydantic schema)
        # We need V1...V28 as a list
        v_features = [row[f'V{i}'] for i in range(1, 29)]
        
        payload = {
            "time": row['Time'],
            "amount": row['Amount'],
            "v_features": v_features
        }
        
        try:
            # Send POST request to your API
            start_time = time.time()
            response = requests.post(API_URL, json=payload)
            latency = (time.time() - start_time) * 1000 # in ms
            
            data = response.json()
            
            # 3. Print the result nicely
            status = data['status']
            color = "\033[92m" if status == "APPROVED" else "\033[91m" # Green or Red
            reset = "\033[0m"
            
            print(f"Tx #{index+1} | Amount: ${row['Amount']:.2f} | Latency: {latency:.0f}ms")
            print(f"   {color}[{status}]{reset} Reason: {data.get('reason', 'N/A')}")
            print(f"   Risk Score: {data.get('risk_score', 0):.4f}")
            print("-" * 40)
            
            # Sleep to simulate real-time traffic (0.5 seconds between swipes)
            time.sleep(0.5)

        except Exception as e:
            print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    simulate()