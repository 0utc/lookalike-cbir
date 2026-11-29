"""Server-side validation of uploaded query images (never trust the browser)."""
from io import BytesIO

from fastapi import UploadFile
from PIL import Image

from api.errors import ApiError

MAX_BYTES = 5 * 1024 * 1024


def is_supported(data: bytes) -> bool:
    """JPEG, PNG or WebP, decided by magic bytes (not by file name or Content-Type)."""
    return (data[:3] == b"\xff\xd8\xff"
            or data[:8] == b"\x89PNG\r\n\x1a\n"
            or (data[:4] == b"RIFF" and data[8:12] == b"WEBP"))


async def read_validated_image(upload: UploadFile) -> bytes:
    """Return the image bytes or raise ApiError 413 / 415 / 422."""
    data = await upload.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ApiError(413, "file_too_large")
    if not data:
        raise ApiError(422, "invalid_image")
    if not is_supported(data):
        raise ApiError(415, "invalid_file_type")
    try:
        with Image.open(BytesIO(data)) as im:
            im.load()  # really decode (catches truncated/corrupt files)
    except Exception:
        raise ApiError(422, "invalid_image")
    return data