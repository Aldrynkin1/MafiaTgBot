from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from app.models.game_room import GameRoom
from app.models.user import User
from app.base.user.base_user_repo import AbstractUserRepository
from app.logger import log_system

class AbstractRoomRepository:
    def __init__(self, db: AsyncSession, bot: Bot):
        self.db = db
        self.user_repo = AbstractUserRepository(db)

        self.bot = bot

    async def get_all_room_members(self, room_id: int) -> List[User] | None:
        get_room = select(GameRoom).where(GameRoom.id == room_id)
        result = await self.db.execute(get_room)
        room = result.scalar_one_or_none()
        if room is None:
            return None
        return room.players

    async def create_invite_link(self, room_id: int) -> str | None:
        get_room = select(GameRoom).where(GameRoom.id == room_id)
        room = await self.db.execute(get_room)

        if room is not None:
            try:
                invite_link_obj = await self.bot.create_chat_invite_link(
                    chat_id=room_id,
                    name="Ссылка для приглашения (лимит человек - 20)",
                    member_limit=20
                )
            except TelegramAPIError as e:
                raise e

        return invite_link_obj.invite_link

    async def get_members_count(self, room_id: int) -> int | None:
        get_room = select(GameRoom).where(GameRoom.id == room_id)
        room_res = await self.db.execute(get_room)
        room = room_res.scalar_one_or_none()
        
        if room is not None:
            return len(room.players)

        return None

    async def get_room_by_id(self, room_id: int) -> GameRoom | None:
        get_room = select(GameRoom).where(GameRoom.id == room_id)
        room_res = await self.db.execute(get_room)
        room = room_res.scalar_one_or_none()

        if room is not None:
            return room

        return None

    async def get_room_by_name(self, room_name: str) -> GameRoom | None:
        get_room = select(GameRoom).where(GameRoom.name == room_name)
        room_res = await self.db.execute(get_room)
        room = room_res.scalar_one_or_none()

        if room is not None:
            return room

        return None

    async def kick_user_from_room(self, user: User, room: GameRoom) -> List[User] | None:
        get_room = select(GameRoom).where(GameRoom.id == room.id)
        room_res = await self.db.execute(get_room)
        this_room = room_res.scalar_one_or_none()
        if this_room is not None:
            this_room.players.remove(user)
            await self.db.commit()
            await self.db.refresh(this_room)
            return this_room.players
        else:
            return None

    async def get_room_members_id(self, room: GameRoom) -> List[int] | None:
        get_room = select(GameRoom).where(GameRoom.id == room.id)
        room_res = await self.db.execute(get_room)
        this_room = room_res.scalar_one_or_none()
        list_ids = []
        if this_room is not None:
            for i in range(len(this_room.players)):
                list_ids.append(this_room.players[i].id)
            return list_ids

        return None

    @log_system("INFO")
    async def create_room(self, name: str, user_id: int) -> GameRoom:
        new_room = GameRoom(name=name, owner_id=user_id)
        new_room.invite_link = await self.create_invite_link(new_room.id)
        self.db.add(new_room)
        await self.db.commit()
        await self.db.refresh(new_room)
        return new_room