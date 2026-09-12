from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.models.game_room import GameRoom
from app.models.user import User

class AbstractUserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_by_id(self, id: int) -> User | None:
        get_user = select(User).where(User.id == id)
        user = await self.db.execute(get_user)
        return user.scalar_one_or_none()

    async def create_user(self, id: int, username: str | None, name: str) -> User:
        new_user = User(tg_id=id, username=username, name=name or username or f"user_{id}")
        self.db.add(new_user)
        await self.db.commit()
        await self.db.refresh(new_user)
        return new_user

    async def get_or_create(self, tg_id: int, username: str | None, nickname: str) -> User:
        query = select(User).where(User.tg_id == tg_id)
        result = await self.db.execute(query)
        user = result.scalar_one_or_none()
        
        if user:
            return user
            
        return await self.create_user(tg_id, username, nickname)

    async def set_state(self, user: User, state: str):
        user.state = state
        await self.db.commit()

    async def ban_user(self, user: User):
        user.banned = True
        await self.db.commit()

    async def get_all_users(self) -> List[int]:
        query = select(User.tg_id).where(User.banned == False)
        res = await self.db.execute(query)

        return List(res.scalars().all())

    async def join_in_room_by_invite_link(self, invite_link: str, user_id) -> tuple[User, GameRoom] | None:
        get_user = select(User).where(User.id == user_id)
        user_result = await self.db.execute(get_user)
        user = user_result.scalar_one_or_none()

        get_link = select(GameRoom).where(GameRoom.invite_link == invite_link)
        link_result = await self.db.execute(get_link)
        link = link_result.scalar_one_or_none()

        return (user, link) if user is not None and link is not None else None

    async def get_user_by_username(self, user_name: str | None) -> User | None:
        get_user = select(User).where(User.name == user_name)
        user = await self.db.execute(get_user)

        return user.scalar_one_or_none()