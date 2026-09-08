"""S3-compatible abstraction (boto3 when installed; path-style for MinIO)."""
from __future__ import annotations
def list_keys(bucket, prefix="", endpoint="http://localhost:9000"):
    try:
        import boto3
        s3=boto3.client("s3",endpoint_url=endpoint,aws_access_key_id="minio",aws_secret_access_key="minio12345")
        out=[]; tok=None
        while True:
            kw={"Bucket":bucket,"Prefix":prefix}
            if tok: kw["ContinuationToken"]=tok
            r=s3.list_objects_v2(**kw)
            out += [o["Key"] for o in r.get("Contents",[])]
            if not r.get("IsTruncated"): break
            tok=r.get("NextContinuationToken")
        return out
    except ImportError:
        return []
