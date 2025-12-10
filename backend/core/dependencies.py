import logging
from functools import lru_cache

import boto3
from botocore.client import Config

from .settings import settings

logger = logging.getLogger(__name__)


@lru_cache()
def get_s3_client():
    """
    Create and cache S3 client.
    This is now testable and injectable!
    """
    try:
        client = boto3.client(
            "s3",
            endpoint_url=settings.AWS_S3_ENDPOINT_URL,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION,
            config=Config(s3={"addressing_style": "path", "signature_version": "s3v4"}),
        )
        logger.info(f"S3 client initialized for endpoint: {settings.AWS_S3_ENDPOINT_URL}")
        return client
    except Exception as e:
        logger.critical(f"Failed to create S3 client: {e}", exc_info=True)
        raise


def get_s3_store():
    """
    Factory function for S3Store.
    Use this with FastAPI Depends()
    """
    from .s3_utils import S3Store

    return S3Store(client=get_s3_client())
