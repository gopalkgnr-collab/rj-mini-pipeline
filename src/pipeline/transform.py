"""
STAGE 2 - TRANSFORM (feature engineering)
Turn clean raw records into model-ready + warehouse-ready form.
This is where a Glue job would derive columns before loading.
"""
import pandas as pd

def transform(clean: pd.DataFrame) -> pd.DataFrame:
    df = clean.copy()
    df["txn_time"] = pd.to_datetime(df["txn_time"])
    df["hour"] = df["txn_time"].dt.hour
    df["is_night"] = ((df["hour"] < 6) | (df["hour"] > 22)).astype(int)
    df["is_transfer"] = (df["category"] == "TRANSFER").astype(int)
    df["is_foreign"] = (df["country"] != "IN").astype(int)
    df["amount_band"] = pd.cut(
        df["amount"], bins=[-1, 1000, 5000, 20000, float("inf")],
        labels=["LOW", "MEDIUM", "HIGH", "VERY_HIGH"])
    print(f"[transform] engineered features for {len(df)} rows")
    return df

if __name__ == "__main__":
    pass
