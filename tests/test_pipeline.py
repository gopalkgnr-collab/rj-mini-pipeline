"""
CI TESTS - what GitHub Actions runs on every push.
If any of these fail, the pipeline is broken and must not ship.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import pandas as pd
from pipeline.validate import validate_file
from pipeline.transform import transform

def _write_temp_csv(tmp_path, rows):
    p = tmp_path / "batch.csv"
    header = "txn_id,account_id,txn_time,amount,category,country,is_fraud\n"
    p.write_text(header + "\n".join(rows))
    return str(p)

def test_validation_quarantines_missing_amount(tmp_path):
    rows = [
        "T1,A1,2026-01-01T10:00:00,100.5,GROCERY,IN,0",
        "T2,A2,2026-01-01T11:00:00,,TRAVEL,US,0",          # missing amount
    ]
    clean = validate_file(_write_temp_csv(tmp_path, rows), quarantine_dir=str(tmp_path))
    assert len(clean) == 1
    assert clean.iloc[0]["txn_id"] == "T1"

def test_validation_catches_bad_type(tmp_path):
    rows = [
        "T1,A1,2026-01-01T10:00:00,abc,GROCERY,IN,0",       # bad amount type
        "T2,A2,2026-01-01T11:00:00,55.0,TRAVEL,US,0",
    ]
    clean = validate_file(_write_temp_csv(tmp_path, rows), quarantine_dir=str(tmp_path))
    assert list(clean["txn_id"]) == ["T2"]

def test_transform_creates_expected_features(tmp_path):
    rows = ["T1,A1,2026-01-01T23:30:00,60000,TRANSFER,US,1"]
    clean = validate_file(_write_temp_csv(tmp_path, rows), quarantine_dir=str(tmp_path))
    feats = transform(clean)
    r = feats.iloc[0]
    assert r["is_night"] == 1
    assert r["is_transfer"] == 1
    assert r["is_foreign"] == 1
    assert str(r["amount_band"]) == "VERY_HIGH"
