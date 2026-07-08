"""
ML STAGE 1 - TRAIN
Trains a fraud-detection model on everything in the warehouse.
Saves the model artifact + its metrics. The artifact is a FILE (not code)
- exactly the code-vs-artifact distinction you drilled.
"""
import sqlite3, json, os, sys
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, f1_score
import joblib

DB = "warehouse/finance.db"
FEATURES = ["amount", "hour", "is_night", "is_transfer", "is_foreign"]

def load_training_data(db_path=DB):
    conn = sqlite3.connect(db_path)
    df = pd.read_sql("SELECT * FROM transactions", conn)
    conn.close()
    df["is_fraud"] = df["is_fraud"].astype(int)
    return df

def train(df, model_path="models/fraud_model.pkl", metrics_path="models/metrics.json"):
    X = df[FEATURES]
    y = df["is_fraud"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    model = RandomForestClassifier(n_estimators=100, class_weight="balanced", random_state=42)
    model.fit(X_tr, y_tr)
    preds = model.predict(X_te)
    metrics = {
        "precision": round(precision_score(y_te, preds, zero_division=0), 3),
        "recall":    round(recall_score(y_te, preds, zero_division=0), 3),
        "f1":        round(f1_score(y_te, preds, zero_division=0), 3),
        "trained_on_rows": len(df),
    }
    os.makedirs("models", exist_ok=True)
    joblib.dump(model, model_path)
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"[train] model saved -> {model_path}")
    print(f"[train] metrics: {metrics}")
    return metrics

if __name__ == "__main__":
    df = load_training_data()
    if df["is_fraud"].sum() < 5:
        print("[train] not enough fraud examples yet - run the pipeline a few more times")
        sys.exit(1)
    train(df)
