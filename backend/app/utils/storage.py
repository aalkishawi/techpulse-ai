"""
S3-compatible object storage client.
Works with MinIO (local dev), AWS S3, Backblaze B2, or any S3-compatible provider.
"""
from __future__ import annotations

import io
import logging
import uuid
from pathlib import Path
from typing import BinaryIO

import boto3
from botocore.config import Config

logger = logging.getLogger(__name__)


class StorageService:
    """S3-compatible storage for uploaded files, generated media, and exports."""

    def __init__(
        self,
        endpoint_url: str = "http://localhost:9000",
        access_key: str = "minioadmin",
        secret_key: str = "minioadmin",
        bucket_name: str = "techpulse",
        region: str = "us-east-1",
    ):
        self.bucket_name = bucket_name
        self.client = boto3.client(
            "s3",
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region,
            config=Config(signature_version="s3v4"),
        )
        self._ensure_bucket()

    def _ensure_bucket(self) -> None:
        try:
            self.client.head_bucket(Bucket=self.bucket_name)
        except Exception:
            try:
                self.client.create_bucket(Bucket=self.bucket_name)
                logger.info(f"Created bucket: {self.bucket_name}")
            except Exception as e:
                logger.warning(f"Could not create bucket: {e}")

    def upload_file(
        self,
        file_data: BinaryIO | bytes,
        tenant_id: str,
        filename: str,
        folder: str = "uploads",
        content_type: str = "application/octet-stream",
    ) -> str:
        """Upload a file and return the storage key."""
        ext = Path(filename).suffix
        key = f"{tenant_id}/{folder}/{uuid.uuid4().hex}{ext}"

        if isinstance(file_data, bytes):
            file_data = io.BytesIO(file_data)

        self.client.upload_fileobj(
            file_data,
            self.bucket_name,
            key,
            ExtraArgs={"ContentType": content_type},
        )
        logger.info(f"Uploaded: {key}")
        return key

    def download_file(self, key: str) -> bytes:
        """Download a file by key."""
        buffer = io.BytesIO()
        self.client.download_fileobj(self.bucket_name, key, buffer)
        buffer.seek(0)
        return buffer.read()

    def get_presigned_url(self, key: str, expires_in: int = 3600) -> str:
        """Generate a presigned URL for file access."""
        return self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket_name, "Key": key},
            ExpiresIn=expires_in,
        )

    def delete_file(self, key: str) -> None:
        """Delete a file by key."""
        self.client.delete_object(Bucket=self.bucket_name, Key=key)

    def list_files(self, tenant_id: str, folder: str = "") -> list[str]:
        """List files for a tenant."""
        prefix = f"{tenant_id}/{folder}" if folder else f"{tenant_id}/"
        response = self.client.list_objects_v2(
            Bucket=self.bucket_name, Prefix=prefix
        )
        return [obj["Key"] for obj in response.get("Contents", [])]
