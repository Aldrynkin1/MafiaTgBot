from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.game_room import GameRoom
from typing import List

from app.base.base_user_repo import AbstractUserRepository

class AbstractRoomRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = AbstractRoomRepository(db)

# async def get_all_room_members(self, room_id: int) -> List[User] | None:
#         if 