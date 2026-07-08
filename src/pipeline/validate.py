"""
STAGE 1 - VALIDATION (the data quality gate)
This is the Glue-job equivalent: protect the warehouse and the model
from bad records. Bad rows go to quarantine, never silently dropped.
This mirrors the validation work you did at Amazon.
"""
import pandas as pd
import os

REQUIRED = ["txn_id", "account_id", "txn_time", "amount", "category", "country"]

def validate_file(path, quarantine_dir="data/processed"):
    df = pd.read_csv(path, dtype=str)               # read as strings first: never trust raw data
    problems = pd.Series([""] * len(df))

    for col in REQUIRED:                             # presence check
        missing = df[col].isna() | (df[col].str.strip() == "")
        problems[missing] += f"missing_{col};"

    amt = pd.to_numeric(df["amount"], errors="coerce")   # type check
    bad_amount = amt.isna() & ~df["amount"].isna() & (df["amount"].str.strip() != "")
    problems[bad_amount] += "bad_amount_type;"

    neg = pd.to_numeric(df["amount"], errors="coerce") < 0
    problems[neg.fillna(False)] += "negative_amount;"
    is_bad = problems != ""
    clean = df[~is_bad].copy()
    quarantined = df[is_bad].copy()
    quarantined["problems"] = problems[is_bad]

    os.makedirs(quarantine_dir, exist_ok=True)
    base = os.path.basename(path).replace(".csv", "")
    qpath = os.path.join(quarantine_dir, f"{base}_quarantine.csv")
    quarantined.to_csv(qpath, index=False)

    clean = clean.copy()
    clean["amount"] = pd.to_numeric(clean["amount"])
    print(f"[validate] {len(df)} in -> {len(clean)} clean, {len(quarantined)} quarantined ({qpath})")
    return clean

if __name__ == "__main__":
    import sys
    validate_file(sys.argv[1])
