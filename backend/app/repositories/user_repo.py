from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import UserMd
from app.repositories.base_repo import BaseRepository


class UserRepository(BaseRepository[UserMd]):
    def __init__(self):
        super().__init__(UserMd)

    async def get_by_username(self, session: AsyncSession, username: str) -> Optional[UserMd]:
        result = await session.execute(
            select(UserMd).where(UserMd.username == username)
        )
        return result.scalars().first()


user_repo = UserRepository()

