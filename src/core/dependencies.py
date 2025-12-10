"""
CORE dependencies - S3, external services, etc.
Things that are not specific to the API layer.
"""

from functools import lru_cache

import boto3
from botocore.client import Config

from src.core.s3_utils import S3StorageClient
from src.core.settings import settings


@lru_cache()
def get_s3_client():
    """Create and cache S3 client"""
    return boto3.client(
        "s3",
        endpoint_url=settings.AWS_S3_ENDPOINT_URL,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        region_name=settings.AWS_REGION,
        config=Config(s3={"addressing_style": "path", "signature_version": "s3v4"}),
    )


def get_s3_store() -> S3StorageClient:
    """Get S3Store instance"""
    return S3StorageClient(
        client=get_s3_client(),
        bucket_name=settings.S3_BUCKET_NAME,
        internal_endpoint=settings.AWS_S3_ENDPOINT_URL,
        public_endpoint=settings.PUBLIC_S3_HOST,
    )
