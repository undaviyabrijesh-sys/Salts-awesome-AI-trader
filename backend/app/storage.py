from pathlib import Path
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from .config import settings

_s3 = boto3.client("s3", region_name=settings.aws_region) if settings.s3_bucket else None


def save_upload(source, object_key: str) -> str:
    if _s3:
        try:
            _s3.upload_fileobj(source, settings.s3_bucket, object_key)
            return f"s3://{settings.s3_bucket}/{object_key}"
        except (BotoCoreError, ClientError) as exc:
            raise RuntimeError(f"Could not save upload to configured S3 bucket: {exc}") from exc

    destination = Path(settings.upload_dir) / object_key
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as output:
        while chunk := source.read(1024 * 1024):
            output.write(chunk)
    return str(destination)


def download_to_local(storage_uri: str) -> str:
    if storage_uri.startswith("s3://"):
        _, remainder = storage_uri.split("s3://", 1)
        bucket, key = remainder.split("/", 1)
        # Preserve the job-specific object path so same-named uploads never collide.
        destination = Path(settings.upload_dir) / key
        destination.parent.mkdir(parents=True, exist_ok=True)
        boto3.client("s3", region_name=settings.aws_region).download_file(bucket, key, str(destination))
        return str(destination)
    return storage_uri
