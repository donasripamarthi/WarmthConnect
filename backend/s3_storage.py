
import os
import boto3
from uuid import uuid4
from botocore.exceptions import ClientError
from botocore.config import Config

S3_REGION = "ap-south-1"

BUCKET_NAME = os.getenv(
    "S3_BUCKET_NAME",
    "warmthconnect-files-2026-8328"
)

s3 = boto3.client(
    "s3",
    region_name=S3_REGION,
    endpoint_url="https://s3.ap-south-1.amazonaws.com",
    config=Config(
        signature_version="s3v4"
    )
)


def upload_file_to_s3(file_data, content_type, extension):
    file_name = f"{uuid4().hex}{extension}"
    object_key = f"donation-photos/{file_name}"

    try:
        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=object_key,
            Body=file_data,
            ContentType=content_type,
            ServerSideEncryption="AES256"
        )
        return object_key

    except ClientError as error:
        print("S3 upload error:", error)
        raise


def generate_presigned_image_url(object_key):
    try:
        return s3.generate_presigned_url(
            ClientMethod="get_object",
            Params={
                "Bucket": BUCKET_NAME,
                "Key": object_key
            },
            ExpiresIn=900
        )

    except ClientError as error:
        print("S3 image URL error:", error)
        raise
