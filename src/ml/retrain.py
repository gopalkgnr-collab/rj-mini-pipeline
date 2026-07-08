"""
ML STAGE 2 - RETRAIN WITH AN EVALUATION GATE
The heart of MLOps, exactly as you drilled it:
a new model is NEVER promoted just because it is new -
it must beat the current champion on the same held-out data.

Champion/challenger:
 1. load ALL warehouse data (old + newly pipelined batches)
 2. train a CHALLENGER on it
 3. evaluate champion vs challenger on the same fresh test split
 4. promote challenger ONLY if F1 >= champion F1  (the gate)
"""
import sqlite3, json, os, shutil
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score

DB = "warehouse/finance.db"
FEATURES = ["amount", "hour", "is_night", "is_transfer", "is_foreign"]
CHAMPION = "models/fraud_model.pkl"

def retrain():
    conn = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM transactions", conn)
    conn.close()
    df["is_fraud"] = df["is_fraud"].astype(int)

    X = df[FEATURES]; y = df["is_fraud"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=7, stratify=y)

    challenger = RandomForestClassifier(n_estimators=100, class_weight="balanced", random_state=7)
    challenger.fit(X_tr, y_tr)
    chal_f1 = f1_score(y_te, challenger.predict(X_te), zero_division=0)

    champ_f1 = -1.0
    if os.path.exists(CHAMPION):
        champion = joblib.load(CHAMPION)
        champ_f1 = f1_score(y_te, champion.predict(X_te), zero_division=0)

    print(f"[retrain] champion F1={champ_f1:.3f}  challenger F1={chal_f1:.3f} "
          f"(on {len(df)} total rows)")

    if chal_f1 >= champ_f1:                      # THE EVALUATION GATE
        if os.path.exists(CHAMPION):             # keep the old version - rollback safety
            shutil.copy(CHAMPION, CHAMPION + ".previous")
        joblib.dump(challenger, CHAMPION)
        with open("models/metrics.json", "w") as f:
            json.dump({"f1": round(chal_f1,3), "trained_on_rows": len(df),
                       "promoted": True}, f, indent=2)
        print("[retrain] GATE PASSED -> challenger promoted to champion "
              "(previous kept as .previous for rollback)")
    else:
        print("[retrain] GATE FAILED -> keeping current champion; challenger discarded")

if __name__ == "__main__":
    retrain()
