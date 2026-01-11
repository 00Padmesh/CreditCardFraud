import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from imblearn.over_sampling import SMOTE
from xgboost import XGBClassifier
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "creditcard.csv")
MODEL_PATH = os.path.join(BASE_DIR, "artifacts", "fraud_xgboost.pkl")

def train():
    print(f"Looking for data at: {DATA_PATH}")
    if not os.path.exists(DATA_PATH):
        print("❌ ERROR: creditcard.csv not found!")
        print("Please download it from Kaggle and place it in 'model_training/data/'")
        return

    print("✅ Data found. Loading...")
    df = pd.read_csv(DATA_PATH)
    
    # 1. SEPARATE FEATURES & TARGET
    # 'Class' is the target (0 = Legit, 1 = Fraud)
    X = df.drop(columns=['Class'])
    y = df['Class']

    # 2. SPLIT DATA (80% Train, 20% Test)
    # We keep 20% aside to simulate 'Live Traffic' later
    print("✂️  Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # 3. HANDLE IMBALANCE (SMOTE)
    # This is the "Visa-Level" engineering step.
    print("⚖️  Applying SMOTE (Generating fake fraud data)...")
    smote = SMOTE(random_state=42)
    X_train_resampled, y_train_resampled = smote.fit_resample(X_train, y_train)
    print(f"   Original Fraud Cases: {sum(y_train)}")
    print(f"   New Fraud Cases:      {sum(y_train_resampled)}")

    # 4. TRAIN XGBOOST
    print("🧠 Training XGBoost Model (This may take 1-2 mins)...")
    model = XGBClassifier(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=5,
        eval_metric='logloss'
    )
    model.fit(X_train_resampled, y_train_resampled)

    # 5. EVALUATE
    print("\n📊 Model Evaluation (Test Data):")
    predictions = model.predict(X_test)
    print(classification_report(y_test, predictions))

    # 6. SAVE ARTIFACT
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"\n💾 SUCCESS: Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    train()