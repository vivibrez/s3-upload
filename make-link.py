#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["boto3"]
# ///
"""Print an upload-page link that lets the holder upload many files under one S3 prefix.

Usage:
  ./make-link.py BUCKET PREFIX [--region eu-central-1] [--hours 24] [--max-mb 2048]

Example:
  ./make-link.py my-bucket incoming/acme-2026-12-11/ --hours 48

Uses your normal AWS credentials (AWS_PROFILE etc.). The link is valid until the
earlier of --hours and the expiry of those credentials (temporary SSO/STS
credentials cap it).
"""
import argparse
import base64
import json

import boto3
from botocore.config import Config

PAGE_URL = "https://vivibrez.github.io/s3-upload/"

ap = argparse.ArgumentParser()
ap.add_argument("bucket")
ap.add_argument("prefix", help="key prefix, e.g. incoming/acme/ (keep the trailing slash)")
ap.add_argument("--region", default=None, help="bucket region (default: from your AWS config)")
ap.add_argument("--hours", type=float, default=24)
ap.add_argument("--max-mb", type=int, default=2048, help="max size per file")
ap.add_argument("--page", default=PAGE_URL)
args = ap.parse_args()

region = args.region or boto3.session.Session().region_name
s3 = boto3.client(
    "s3",
    region_name=region,
    endpoint_url=f"https://s3.{region}.amazonaws.com",  # regional: the global one may redirect, which breaks CORS
    config=Config(signature_version="s3v4", s3={"addressing_style": "virtual"}),
)

post = s3.generate_presigned_post(
    Bucket=args.bucket,
    Key=args.prefix + "${filename}",
    Conditions=[
        ["starts-with", "$Content-Type", ""],
        ["content-length-range", 0, args.max_mb * 1024 * 1024],
    ],
    ExpiresIn=int(args.hours * 3600),
)

token = base64.urlsafe_b64encode(json.dumps(post, separators=(",", ":")).encode()).decode().rstrip("=")
print(f"{args.page}#{token}")
