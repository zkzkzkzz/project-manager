import logging
import uuid

from botocore.exceptions import ClientError
from fastapi import HTTPException, UploadFile

from src.core.settings import settings

logger = logging.getLogger(__name__)


class S3Store:
    """
    S3 storage service.
    Accepts client as dependency instead of creating it globally.
    """

    def __init__(self, client):
        """
        Initialize with injected S3 client

        Args:
            client: Boto3 S3 client instance
        """
        self.client = client
        self.bucket = settings.S3_BUCKET_NAME
        self.internal_endpoint = settings.AWS_S3_ENDPOINT_URL
        # Use settings, not os.getenv
        self.public_endpoint = settings.PUBLIC_S3_HOST or settings.AWS_S3_ENDPOINT_URL

    @staticmethod
    def make_key(project_id: int, filename: str) -> str:
        """Generate a unique S3 key for a file"""
        uid = uuid.uuid4()
        return f"projects/{project_id}/uploads/{uid}_{filename}"

    def upload(self, file: UploadFile, project_id: int) -> str:
        """Upload file and return the S3 key"""
        name = file.filename or "unnamed"
        key = self.make_key(project_id, name)

        try:
            self.client.upload_fileobj(
                file.file,
                self.bucket,
                key,
                ExtraArgs={"ContentType": file.content_type},
            )
            logger.info(f"Successfully uploaded file to S3: {key}")
            return key
        except ClientError as ce:
            msg = ce.response.get("Error", {}).get("Message", str(ce))
            logger.error(f"S3 upload failed for key {key}: {msg}")
            raise HTTPException(500, f"S3 upload failed: {msg}")

    def delete(self, key: str) -> bool:
        """Delete object from S3"""
        try:
            self.client.delete_object(Bucket=self.bucket, Key=key)
            logger.info(f"Successfully deleted S3 object: {key}")
            return True
        except ClientError as ce:
            logger.error(f"Failed to delete S3 object {key}: {ce}")
            # Raise exception instead of returning False
            raise HTTPException(500, f"Failed to delete S3 object: {str(ce)}")

    def presign(self, key: str, expires: int = 3600) -> str:
        """Generate presigned URL for object"""
        try:
            internal_url = self.client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket, "Key": key},
                ExpiresIn=expires,
            )
            # Replace internal endpoint with public if configured
            public_url = internal_url.replace(self.internal_endpoint, self.public_endpoint)
            return public_url
        except ClientError as ce:
            logger.error(f"Failed to presign URL for key {key}: {ce}")
            # Raise exception instead of returning None
            raise HTTPException(500, f"Failed to generate presigned URL: {str(ce)}")
