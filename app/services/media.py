from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.media import Media
from app.models.visibility import Visibility
from app.services.upload_validation import ValidatedUpload
from app.storage.s3 import storage


class MediaService:
    @staticmethod
    async def create_user_media(
            db: AsyncSession,
            upload: ValidatedUpload,
            user_id: int,
            is_avatar: bool = False,
            title: str = None,
            description: str = None,
            visibility: Visibility = Visibility.PUBLIC,
    ) -> Media:
        folder = "avatars" if is_avatar else "posts"
        file_url = await storage.upload_file(upload, folder=folder)

        if is_avatar:
            await db.execute(
                update(Media).where(Media.owner_id == user_id, Media.is_avatar == True).values(is_avatar=False)
            )

        db_media = Media(
            title=title if title else ("Avatar" if is_avatar else "Untitled"),
            description=description if description else ("User Profile Avatar" if is_avatar else ""),
            file_url=file_url,
            file_type=upload.kind,
            is_avatar=is_avatar,
            owner_id=user_id,
            visibility=visibility,
        )

        db.add(db_media)
        await db.commit()
        await db.refresh(db_media)

        return db_media
