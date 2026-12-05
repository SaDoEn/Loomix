from dataclasses import dataclass

from fastapi import HTTPException, UploadFile, status

MB = 1024 * 1024
LIMITS_MB = {"image": 10, "video": 100}
MP4_BRANDS = {b"isom", b"iso2", b"mp41", b"mp42", b"avc1", b"dash"}


@dataclass(frozen=True)
class ValidatedUpload:
    content: bytes
    extension: str
    content_type: str
    kind: str


def detect_type(head: bytes) -> tuple[str, str, str] | None:
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg", "image/jpeg", "image"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png", "image/png", "image"
    if head.startswith(b"GIF8"):
        return "gif", "image/gif", "image"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp", "image/webp", "image"
    if head.startswith(b"\x1a\x45\xdf\xa3"):
        return "webm", "video/webm", "video"
    if head[4:8] == b"ftyp" and head[8:12] in MP4_BRANDS:
        return "mp4", "video/mp4", "video"
    return None


async def read_validated_upload(file: UploadFile, allowed_kinds: set[str]) -> ValidatedUpload:
    biggest_limit = max(LIMITS_MB[kind] for kind in allowed_kinds) * MB
    content = await file.read(biggest_limit + 1)

    detected = detect_type(content[:16])
    if detected is None or detected[2] not in allowed_kinds:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Непідтримуваний тип файлу")

    extension, content_type, kind = detected
    if len(content) > LIMITS_MB[kind] * MB:
        raise HTTPException(
            status.HTTP_413_CONTENT_TOO_LARGE,
            f"Файл завеликий (максимум {LIMITS_MB[kind]} МБ)",
        )
    return ValidatedUpload(content, extension, content_type, kind)
