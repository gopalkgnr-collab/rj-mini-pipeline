"""
THE ORCHESTRATOR - runs the whole pipeline end to end.
This file plays the role Airflow plays at Raymond James:
it sequences the stages and stops if any stage fails.

    generate -> validate -> transform -> load

Run:  python3 run_pipeline.py
"""
import sys
sys.path.insert(0, "src")

from pipeline.generate_data import generate_batch
from pipeline.validate import validate_file
from pipeline.transform import transform
from pipeline.load import load

def main():
    print("=== PIPELINE START ===")
    raw_path = generate_batch()          # stage 0: new data lands (S3 stand-in)
    clean    = validate_file(raw_path)   # stage 1: quality gate + quarantine
    features = transform(clean)          # stage 2: feature engineering
    batch_id = load(features)            # stage 3: load to warehouse (Redshift stand-in)
    print(f"=== PIPELINE COMPLETE (batch {batch_id}) ===")

if __name__ == "__main__":
    main()
