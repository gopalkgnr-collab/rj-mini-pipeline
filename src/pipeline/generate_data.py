"""
STAGE 0 - DATA GENERATOR (simulates the upstream source system)
At Raymond James, data arrives from source systems into S3.
Here we generate realistic banking transactions as CSV files into data/raw/
(our stand-in for the S3 landing bucket).
Some records are deliberately malformed so the validation stage has real work.
"""
import csv, random, os
from datetime import datetime, timedelta

random.seed()  # different data each run, like real life

CATEGORIES = ["GROCERY", "TRAVEL", "ELECTRONICS", "TRANSFER", "DINING", "UTILITIES"]
COUNTRIES = ["IN", "US", "SG", "AE", "IE"]

def generate_batch(n=500, out_dir="data/raw"):
    os.makedirs(out_dir, exist_ok=True)
    batch_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(out_dir, f"transactions_{batch_id}.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["txn_id","account_id","txn_time","amount","category","country","is_fraud"])
        base = datetime.now() - timedelta(days=1)
        for i in range(n):
            txn_id = f"T{batch_id}{i:04d}"
            account_id = f"A{random.randint(100,199)}"
            txn_time = (base + timedelta(seconds=random.randint(0,86400))).isoformat()
            # fraud pattern: high-value transfers at odd hours from certain accounts
            is_fraud = 0
            category = random.choice(CATEGORIES)
            amount = round(random.uniform(5, 2000), 2)
            if random.random() < 0.06:                     # ~6% fraud
                is_fraud = 1
                category = "TRANSFER"
                amount = round(random.uniform(5000, 90000), 2)
            country = random.choice(COUNTRIES)
            # deliberately corrupt ~3% of rows so validation has work to do
            roll = random.random()
            if roll < 0.01:
                amount = ""                                # missing amount
            elif roll < 0.02:
                account_id = ""                            # missing account
            elif roll < 0.03:
                amount = "notanumber"                      # bad type
            w.writerow([txn_id, account_id, txn_time, amount, category, country, is_fraud])
    print(f"[generate] wrote {n} rows -> {path}")
    return path

if __name__ == "__main__":
    generate_batch()
