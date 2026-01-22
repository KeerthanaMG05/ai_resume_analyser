"""Helpers for interacting with S3-compatible storage."""

from typing import Optional

import boto3

from core.config import settings


def get_s3_client():
    return boto3.client(
        "s3",
        region_name=settings.s3_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
    )


def upload_file(key: str, data: bytes, content_type: Optional[str] = None) -> str:
    client = get_s3_client()
    client.put_object(Bucket=settings.s3_bucket_name, Key=key, Body=data, ContentType=content_type)
    return key


