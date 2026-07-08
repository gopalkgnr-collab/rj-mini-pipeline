"""
ML STAGE 3 - REAL-TIME SCORING (simulated stream)
This simulates what 'handling real-time data' means:
transactions arrive ONE AT A TIME; each is scored in milliseconds
by the deployed champion model; frauds are flagged to a live log.

Run this, and in a second terminal run:  tail -f logs/alerts.log
That is exactly the production-watching workflow.
"""
import time, os, sys
import pandas as pd
import joblib
sys.path.insert(0, "src")
from pipeline.generate_data import generate_batch
from pipeline.validate import validate_file
from pipeline.transform import transform

FEATURES = ["amount", "hour", "is_night", "is_transfer", "is_foreign"]

def stream(n_events=40, delay=0.4):
    model = joblib.load("models/fraud_model.pkl")     # champion loaded ONCE at startup
    raw = generate_batch(n=n_events, out_dir="data/raw")
    clean = validate_file(raw)
    feats = transform(clean)
    os.makedirs("logs", exist_ok=True)
    print(f"[stream] scoring {len(feats)} live events... (tail -f logs/alerts.log to watch)")
    with open("logs/alerts.log", "a") as logf:
        for _, row in feats.iterrows():
            x = pd.DataFrame([row[FEATURES]])
            pred = model.predict(x)[0]
            proba = model.predict_proba(x)[0][1]
            line = (f"{row['txn_id']} amount={row['amount']:<9} "
                    f"fraud_prob={proba:.2f} -> {'FRAUD-ALERT' if pred==1 else 'ok'}")
            if pred == 1:
                logf.write(line + "\n"); logf.flush()
            print("  " + line)
            time.sleep(delay)
    print("[stream] done")

if __name__ == "__main__":
    stream()
