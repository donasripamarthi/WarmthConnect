
from fastapi import APIRouter, UploadFile, File, HTTPException
from botocore.exceptions import ClientError
from backend.s3_storage import generate_presigned_image_url
from backend.s3_storage import upload_file_to_s3

router = APIRouter(
    prefix="/uploads",
    tags=["S3 File Uploads"]
)

MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp"
}


@router.post("/")
async def upload_donation_photo(
    file: UploadFile = File(...)
):
    content_type = file.content_type

    if content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are allowed"
        )

    file_data = await file.read(MAX_FILE_SIZE + 1)

    if not file_data:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(file_data) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 5 MB"
        )

    extension = ALLOWED_TYPES[content_type]

    # Basic file-signature validation
    valid_signature = (
        (content_type == "image/jpeg" and file_data.startswith(b"\xff\xd8\xff"))
        or (content_type == "image/png" and file_data.startswith(b"\x89PNG\r\n\x1a\n"))
        or (
            content_type == "image/webp"
            and len(file_data) >= 12
            and file_data.startswith(b"RIFF")
            and file_data[8:12] == b"WEBP"
        )
    )

    if not valid_signature:
        raise HTTPException(
            status_code=400,
            detail="The file content does not match its image type"
        )

    try:
        object_key = upload_file_to_s3(
            file_data,
            content_type,
            extension
        )

        return {
            "message": "Image uploaded successfully",
            "bucket": "warmthconnect-files-2026-8328",
            "file_key": object_key
        }

    except ClientError as error:
        print("S3 upload error:", error.response.get("Error"))
        raise HTTPException(
            status_code=500,
            detail="Could not upload image to S3. Check backend logs."
        )
@router.get("/view")
def view_donation_photo(key: str):
    if not key or not key.startswith("donation-photos/"):
        raise HTTPException(
            status_code=400,
            detail="Invalid image key"
        )

    try:
        image_url = generate_presigned_image_url(key)

        return {
            "message": "Temporary image URL generated",
            "image_url": image_url,
            "expires_in": 900
        }

    except ClientError:
        raise HTTPException(
            status_code=500,
            detail="Unable to generate image URL"
        )