import os
import urllib.parse
import boto3

from pipeline import run_pipeline

s3 = boto3.client("s3")

# Where Lambda can write temporary files
TMP_DIR = "/tmp"


def lambda_handler(event, context):
    # S3 event contains bucket + key
    record = event["Records"][0]
    bucket = record["s3"]["bucket"]["name"]
    key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])

    # Only process uploads in raw/
    if not key.startswith("raw/"):
        print(f"Skipping non-raw object: s3://{bucket}/{key}")
        return {"skipped": True, "reason": "not in raw/"}

    base_name = os.path.basename(key)  # e.g., input.png
    stem, _ext = os.path.splitext(base_name)

    local_in = os.path.join(TMP_DIR, base_name)
    local_out_dir = os.path.join(TMP_DIR, f"out_{stem}")
    os.makedirs(local_out_dir, exist_ok=True)

    print(f"Downloading s3://{bucket}/{key} -> {local_in}")
    s3.download_file(bucket, key, local_in)

    print("Running pipeline...")
    run_pipeline(local_in, local_out_dir)

    # Upload outputs
    out_prefix = f"processed/{stem}/"
    outputs = ["mask.png", "overlay.png", "features.csv"]

    for fname in outputs:
        local_path = os.path.join(local_out_dir, fname)
        s3_key_out = out_prefix + fname
        print(f"Uploading {local_path} -> s3://{bucket}/{s3_key_out}")
        s3.upload_file(local_path, bucket, s3_key_out)

    print("Done.")
    return {"ok": True, "input": f"s3://{bucket}/{key}", "output_prefix": f"s3://{bucket}/{out_prefix}"}
