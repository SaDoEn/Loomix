from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.interactions import CircleMember


class CircleRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def find(self, owner_id: int, member_id: int) -> CircleMember | None:
        result = await self.db.execute(
            select(CircleMember).where(
                CircleMember.owner_id == owner_id, CircleMember.member_id == member_id
            )
        )
        return result.scalar_one_or_none()

    async def add(self, owner_id: int, member_id: int) -> None:
        self.db.add(CircleMember(owner_id=owner_id, member_id=member_id))
        await self.db.commit()

    async def remove(self, member: CircleMember) -> None:
        await self.db.delete(member)
        await self.db.commit()

    async def member_ids(self, owner_id: int) -> set[int]:
        result = await self.db.execute(
            select(CircleMember.member_id).where(CircleMember.owner_id == owner_id)
        )
        return set(result.scalars())

    async def owner_ids(self, member_id: int) -> set[int]:
        result = await self.db.execute(
            select(CircleMember.owner_id).where(CircleMember.member_id == member_id)
        )
        return set(result.scalars())
