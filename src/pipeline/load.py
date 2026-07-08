"""
STAGE 3 - LOAD (into the warehouse)
SQLite stands in for Redshift here: same SQL thinking, zero cost.
Loading is append-only with a batch_id so every run is traceable (lineage).
"""
import sqlite3
import os
import pandas as pd
from datetime import datetime

DB = "warehouse/finance.db"

def load(df: pd.DataFrame, db_path=DB):
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
    batch_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    df = df.copy()
    df["batch_id"] = batch_id
    df["txn_time"] = df["txn_time"].astype(str)
    df["amount_band"] = df["amount_band"].astype(str)
    conn = sqlite3.connect(db_path)
    df.to_sql("transactions", conn, if_exists="append", index=False)
    n = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
    conn.close()
    print(f"[load] appended {len(df)} rows (batch {batch_id}); warehouse now holds {n} rows")
    return batch_id

if __name__ == "__main__":
    pass
