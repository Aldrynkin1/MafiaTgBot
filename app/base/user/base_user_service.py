from app.base.user.base_user_repo import AbstractUserRepository
from app.models.user import User
from typing import cast


class AbstractUserService:
    def __init__(self, db):
        self.db = db
        self.user_repo = AbstractUserRepository(db)

    async def get_user_by_id(self, user_id: int) -> User | None:
        user = await self.user_repo.get_user_by_id(user_id)
        return cast(User | None, user)

    async def get_user_by_name(self, user_name: str | None) -> User | None:
        user = await self.user_repo.get_user_by_username(user_name)
        return cast(User | None, user)

    async def get_user_by_tg_id(self, tg_id: int) -> User | None:
        return cast(User | None, await self.user_repo.get_user_by_tg_id(tg_id))

    async def get_or_create_user(self, tg_id: int, username: str | None, nickname: str) -> User:
        return cast(User, await self.user_repo.get_or_create(tg_id, username, nickname))

    async def ban_user(self, user: User) -> None:
        await self.user_repo.ban_user(user)

    async def set_state(self, user: User, state: str) -> None:
        await self.user_repo.set_state(user, state)

    async def update_role(self, user_id: int, role: str) -> None:
        await self.user_repo.update_user_role(user_id, role)
