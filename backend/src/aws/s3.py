"""S3 storage client wrapper with typed dataclass results and error handling."""

from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
import logging
from pathlib import Path
from typing import Any, BinaryIO, NoReturn

from botocore.exceptions import BotoCoreError, ClientError
from config import settings

from .infra import AWSClient

logger = logging.getLogger(__name__)

_NOT_FOUND_CODES = frozenset({"NoSuchKey", "404", "NotFound", "NoSuchBucket"})
_DEFAULT_CHUNK_BYTES = 64 * 1024


class S3Error(RuntimeError):
    """Base error raised for S3 operation failures."""


class S3NotFoundError(S3Error):
    """Raised when the requested S3 object or bucket does not exist."""


class S3ObjectTooLargeError(S3Error):
    """Raised when an S3 object exceeds the configured byte limit."""


@dataclass(frozen=True)
class S3Object:
    """Result returned by S3Client.get."""

    bucket: str
    key: str
    body: bytes
    content_type: str | None = None
    etag: str | None = None
    content_length: int | None = None


@dataclass(frozen=True)
class S3PutResult:
    """Result returned by S3Client.put."""

    bucket: str
    key: str
    etag: str | None = None
    version_id: str | None = None


@dataclass(frozen=True)
class S3PresignedUpload:
    """Result returned by S3Client.generate_presigned_upload_url."""

    bucket: str
    key: str
    url: str
    expires_in: int
    content_type: str | None = None


@dataclass(frozen=True)
class S3ObjectMetadata:
    """Result returned by S3Client.head."""

    bucket: str
    key: str
    content_length: int | None = None
    content_type: str | None = None
    etag: str | None = None
    last_modified: datetime | None = None
    metadata: dict[str, str] | None = None


class S3Client:
    """Typed S3 wrapper backed by a boto3 S3 client and centralized settings."""

    def __init__(
        self,
        s3_client: Any | None = None,
        bucket_name: str | None = None,
    ) -> None:
        self._s3 = s3_client if s3_client is not None else AWSClient().s3()
        self.bucket_name = bucket_name or settings.S3_BUCKET_NAME
        if not self.bucket_name:
            raise ValueError("S3 bucket name must not be empty")

    def _resolve_target(self, key: str, bucket_name: str | None) -> tuple[str, str]:
        if not key:
            raise ValueError("S3 key must not be empty")
        return bucket_name or self.bucket_name, key

    def _raise_client_error(self, exc: ClientError, operation: str, bucket: str, key: str) -> NoReturn:
        code = exc.response.get("Error", {}).get("Code", "")
        if code in _NOT_FOUND_CODES:
            logger.warning("aws.s3.%s_not_found bucket=%s key=%s code=%s", operation, bucket, key, code)
            raise S3NotFoundError(f"S3 object not found: s3://{bucket}/{key}") from exc
        logger.exception("aws.s3.%s_failed bucket=%s key=%s code=%s", operation, bucket, key, code)
        raise S3Error(f"Failed to {operation} s3://{bucket}/{key}: {exc}") from exc

    @staticmethod
    def _read_stream_bounded(stream: Any, bucket: str, key: str, max_bytes: int | None) -> bytes:
        chunks = bytearray()
        while True:
            to_read = _DEFAULT_CHUNK_BYTES if max_bytes is None else min(_DEFAULT_CHUNK_BYTES, max_bytes - len(chunks) + 1)
            chunk = stream.read(to_read)
            if not chunk:
                break
            chunks.extend(chunk)
            if max_bytes is not None and len(chunks) > max_bytes:
                raise S3ObjectTooLargeError(
                    f"S3 object s3://{bucket}/{key} exceeds max size ({max_bytes} bytes)"
                )
        return bytes(chunks)

    def get(
        self,
        key: str,
        *,
        bucket_name: str | None = None,
        max_bytes: int | None = None,
    ) -> S3Object:
        """Fetch an object from S3 with optional size limit and return its bytes and metadata."""
        if max_bytes is not None and max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        bucket, key = self._resolve_target(key, bucket_name)

        logger.debug("aws.s3.get bucket=%s key=%s", bucket, key)
        try:
            response = self._s3.get_object(Bucket=bucket, Key=key)
            content_length = response.get("ContentLength")
            with closing(response["Body"]) as stream:
                if max_bytes is not None and isinstance(content_length, int) and content_length > max_bytes:
                    raise S3ObjectTooLargeError(
                        f"S3 object s3://{bucket}/{key} exceeds max size ({content_length} > {max_bytes} bytes)"
                    )
                body = self._read_stream_bounded(stream, bucket, key, max_bytes)
        except S3Error:
            raise
        except ClientError as exc:
            self._raise_client_error(exc, "get", bucket, key)
        except (BotoCoreError, OSError) as exc:
            logger.exception("aws.s3.get_failed bucket=%s key=%s", bucket, key)
            raise S3Error(f"Failed to get s3://{bucket}/{key}: {exc}") from exc

        return S3Object(
            bucket=bucket,
            key=key,
            body=body,
            content_type=response.get("ContentType"),
            etag=response.get("ETag"),
            content_length=content_length,
        )

    def get_bounded(
        self,
        key: str,
        *,
        max_bytes: int,
        bucket_name: str | None = None,
    ) -> S3Object:
        """Fetch an object from S3 enforcing a strict upper byte bound."""
        return self.get(key, bucket_name=bucket_name, max_bytes=max_bytes)

    def download_to_file(
        self,
        key: str,
        destination: Path,
        *,
        max_bytes: int | None = None,
        bucket_name: str | None = None,
    ) -> S3ObjectMetadata:
        """Stream an S3 object to a local file with optional byte limit and deterministic cleanup."""
        if max_bytes is not None and max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        bucket, key = self._resolve_target(key, bucket_name)
        total = 0
        try:
            response = self._s3.get_object(Bucket=bucket, Key=key)
            content_length = response.get("ContentLength")
            with closing(response["Body"]) as stream:
                if max_bytes is not None and isinstance(content_length, int) and content_length > max_bytes:
                    raise S3ObjectTooLargeError(
                        f"S3 object s3://{bucket}/{key} exceeds max size ({content_length} > {max_bytes} bytes)"
                    )
                destination.parent.mkdir(parents=True, exist_ok=True)
                with destination.open("wb") as out:
                    while True:
                        to_read = (
                            _DEFAULT_CHUNK_BYTES
                            if max_bytes is None
                            else min(_DEFAULT_CHUNK_BYTES, max_bytes - total + 1)
                        )
                        chunk = stream.read(to_read)
                        if not chunk:
                            break
                        total += len(chunk)
                        if max_bytes is not None and total > max_bytes:
                            raise S3ObjectTooLargeError(
                                f"S3 object s3://{bucket}/{key} exceeds max size ({max_bytes} bytes)"
                            )
                        out.write(chunk)
        except S3Error:
            destination.unlink(missing_ok=True)
            raise
        except ClientError as exc:
            destination.unlink(missing_ok=True)
            self._raise_client_error(exc, "get", bucket, key)
        except (BotoCoreError, OSError) as exc:
            destination.unlink(missing_ok=True)
            logger.exception("aws.s3.download_failed bucket=%s key=%s", bucket, key)
            raise S3Error(f"Failed to download s3://{bucket}/{key}: {exc}") from exc

        return S3ObjectMetadata(
            bucket=bucket,
            key=key,
            content_length=content_length if isinstance(content_length, int) else total,
            content_type=response.get("ContentType"),
            etag=response.get("ETag"),
            last_modified=response.get("LastModified"),
            metadata=response.get("Metadata"),
        )

    def put(
        self,
        key: str,
        body: bytes | str | BinaryIO,
        *,
        content_type: str | None = None,
        metadata: dict[str, str] | None = None,
        bucket_name: str | None = None,
    ) -> S3PutResult:
        """Upload bytes, UTF-8 text, or a seekable binary stream to S3."""
        bucket, key = self._resolve_target(key, bucket_name)
        payload = body.encode("utf-8") if isinstance(body, str) else body

        params: dict[str, Any] = {
            "Bucket": bucket,
            "Key": key,
            "Body": payload,
        }
        if content_type is not None:
            params["ContentType"] = content_type
        if metadata is not None:
            params["Metadata"] = metadata

        try:
            response = self._s3.put_object(**params)
        except (BotoCoreError, ClientError) as exc:
            logger.exception("aws.s3.put_failed bucket=%s key=%s", bucket, key)
            raise S3Error(f"Failed to put s3://{bucket}/{key}: {exc}") from exc

        logger.info("aws.s3.put bucket=%s key=%s bytes=%s", bucket, key,
                    len(payload) if isinstance(payload, bytes) else "streamed")
        return S3PutResult(
            bucket=bucket,
            key=key,
            etag=response.get("ETag"),
            version_id=response.get("VersionId"),
        )

    def generate_presigned_upload_url(
        self,
        key: str,
        *,
        content_type: str | None = None,
        expires_in: int = 3600,
        bucket_name: str | None = None,
    ) -> S3PresignedUpload:
        """Generate a presigned S3 PUT URL for direct frontend uploads."""
        bucket, key = self._resolve_target(key, bucket_name)
        if expires_in <= 0:
            raise ValueError("expires_in must be a positive integer")

        params: dict[str, Any] = {"Bucket": bucket, "Key": key}
        if content_type is not None:
            params["ContentType"] = content_type

        try:
            url = self._s3.generate_presigned_url(
                "put_object",
                Params=params,
                ExpiresIn=expires_in,
            )
        except (BotoCoreError, ClientError) as exc:
            logger.exception("aws.s3.presign_put_failed bucket=%s key=%s", bucket, key)
            raise S3Error(f"Failed to generate presigned upload URL for s3://{bucket}/{key}: {exc}") from exc

        logger.info("aws.s3.presign_put bucket=%s key=%s expires_in=%d", bucket, key, expires_in)
        return S3PresignedUpload(
            bucket=bucket,
            key=key,
            url=url,
            expires_in=expires_in,
            content_type=content_type,
        )

    def head(self, key: str, *, bucket_name: str | None = None) -> S3ObjectMetadata:
        """Verify an object exists in S3 via HeadObject and return its metadata."""
        bucket, key = self._resolve_target(key, bucket_name)

        logger.debug("aws.s3.head bucket=%s key=%s", bucket, key)
        try:
            response = self._s3.head_object(Bucket=bucket, Key=key)
        except ClientError as exc:
            self._raise_client_error(exc, "head", bucket, key)
        except BotoCoreError as exc:
            logger.exception("aws.s3.head_failed bucket=%s key=%s", bucket, key)
            raise S3Error(f"Failed to head s3://{bucket}/{key}: {exc}") from exc

        return S3ObjectMetadata(
            bucket=bucket,
            key=key,
            content_length=response.get("ContentLength"),
            content_type=response.get("ContentType"),
            etag=response.get("ETag"),
            last_modified=response.get("LastModified"),
            metadata=response.get("Metadata"),
        )
