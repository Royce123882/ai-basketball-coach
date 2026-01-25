import io
import logging
import os
import uuid
from typing import BinaryIO

from app.config import get_settings
from minio import Minio
from minio.error import S3Error

logger = logging.getLogger(__name__)


class StorageService:
    def __init__(self):
        settings = get_settings()
        self.client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure
        )
        self.bucket = settings.minio_bucket
        self._internal_endpoint = settings.minio_endpoint
        self._public_endpoint = settings.minio_public_endpoint or settings.minio_endpoint
        self._ensure_bucket()

    def _ensure_bucket(self):
        """Ensure the bucket exists."""
        try:
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
        except S3Error:
            logger.exception("Error ensuring bucket")

    def upload_video(self, file: BinaryIO, original_filename: str, content_type: str) -> tuple[str, str]:
        """
        Upload a video file to MinIO.
        Returns (storage_path, unique_filename)
        """
        # Generate unique filename
        ext = os.path.splitext(original_filename)[1]
        unique_filename = f"{uuid.uuid4()}{ext}"
        storage_path = f"uploads/{unique_filename}"

        # Get file size
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)

        # Upload to MinIO
        self.client.put_object(
            self.bucket,
            storage_path,
            file,
            file_size,
            content_type=content_type
        )

        return storage_path, unique_filename

    def get_video_url(self, storage_path: str) -> str:
        """Get URL for video streaming (bucket is public)."""
        return f"http://{self._public_endpoint}/{self.bucket}/{storage_path}"

    def download_video(self, storage_path: str) -> bytes:
        """Download video content from MinIO."""
        try:
            response = self.client.get_object(self.bucket, storage_path)
            return response.read()
        finally:
            response.close()
            response.release_conn()

    def download_to_file(self, storage_path: str, local_path: str) -> str:
        """Download video to a local file."""
        self.client.fget_object(self.bucket, storage_path, local_path)
        return local_path

    def upload_frame(self, frame_data: bytes, frame_name: str) -> str:
        """Upload a frame image to MinIO."""
        storage_path = f"frames/{frame_name}"
        self.client.put_object(
            self.bucket,
            storage_path,
            io.BytesIO(frame_data),
            len(frame_data),
            content_type="image/jpeg"
        )
        return storage_path

    def delete_video(self, storage_path: str):
        """Delete a video from MinIO."""
        try:
            self.client.remove_object(self.bucket, storage_path)
        except S3Error:
            logger.exception("Error deleting video")
