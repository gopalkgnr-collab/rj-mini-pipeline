"""
BOTO3 BRIDGE - the optional real-AWS step.
If you create a free AWS account and configure credentials
(aws configure), this uploads your raw batches to a real S3 bucket
and lists them back - your first genuine service-to-service moment.

Without credentials it fails gracefully and tells you what to do,
so the local project never breaks.

Usage:
  python3 src/pipeline/s3_bridge.py upload <bucket-name>
  python3 src/pipeline/s3_bridge.py list   <bucket-name>
"""
import sys, os, glob

def get_client():
    try:
        import boto3
        from botocore.exceptions import NoCredentialsError, ClientError
        return boto3.client("s3"), NoCredentialsError, ClientError
    except ImportError:
        print("boto3 not installed. Run: pip install boto3")
        sys.exit(1)

def upload(bucket):
    s3, NoCreds, ClientError = get_client()
    files = glob.glob("data/raw/*.csv")
    if not files:
        print("No raw files yet - run the pipeline first."); return
    try:
        for f in files:
            key = f"landing/{os.path.basename(f)}"
            s3.upload_file(f, bucket, key)
            print(f"[s3] uploaded {f} -> s3://{bucket}/{key}")
    except NoCreds:
        print("No AWS credentials found. Run: aws configure")
    except ClientError as e:
        print(f"AWS error: {e}")

def list_bucket(bucket):
    s3, NoCreds, ClientError = get_client()
    try:
        resp = s3.list_objects_v2(Bucket=bucket, Prefix="landing/")
        for obj in resp.get("Contents", []):
            print(f"[s3] {obj['Key']}  ({obj['Size']} bytes)")
    except NoCreds:
        print("No AWS credentials found. Run: aws configure")
    except ClientError as e:
        print(f"AWS error: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("upload", "list"):
        print(__doc__); sys.exit(1)
    (upload if sys.argv[1] == "upload" else list_bucket)(sys.argv[2])
