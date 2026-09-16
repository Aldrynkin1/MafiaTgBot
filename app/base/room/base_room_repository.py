from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List
from aiogram import Bot

from app.models.game_room import GameRoom
from app.models.user import User
from app.base.user.base_user_repo import AbstractUserRepository
from app import mafia_engine
from app.logger import log_system

class AbstractRoomRepository:
    def __init__(self, db: AsyncSession, bot: Bot):
        self.db = db
        self.user_repo = AbstractUserRepository(db)
        self.bot = bot
        self.game_engine = mafia_engine.MafiaLogic()

    async def get_all_room_members(self, room_id: int) -> List[User] | None:
        get_room = select(GameRoom).where(GameRoom.id == room_id).options(selectinload(GameRoom.players))
        result = await self.db.execute(get_room)
        room = result.scalar_one_or_none()
        if room is None:
            return None
        return room.players

    async def create_invite_link(self, room_id: int) -> str | None:
        bot_info = await self.bot.get_me()
        bot_username = bot_info.username

        invite_link = f'https://t.me/{bot_username}?start=room_{room_id}'

        return invite_link if invite_link is not None else None

    async def get_members_count(self, room_id: int) -> int | None:
        get_room = select(GameRoom).where(GameRoom.id == room_id)
        room_res = await self.db.execute(get_room)
        room = room_res.scalar_one_or_none()
        
        if room is not None:
            return len(room.players) + 1

        return None

    async def get_room_by_id(self, room_id: int) -> GameRoom | None:
        get_room = select(GameRoom).where(GameRoom.id == room_id).options(selectinload(GameRoom.players))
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

    async def get_room_by_invite_link(self, invite_link: str) -> GameRoom | None:
        get_room = select(GameRoom).where(GameRoom.invite_link == invite_link).options(selectinload(GameRoom.players))
        room_res = await self.db.execute(get_room)
        return room_res.scalar_one_or_none()

    async def kick_user_from_room(self, user: User, room: GameRoom) -> List[User] | None:
        get_room = select(GameRoom).where(GameRoom.id == room.id).options(selectinload(GameRoom.players))
        room_res = await self.db.execute(get_room)
        this_room = room_res.scalar_one_or_none()
        if this_room is not None:
            this_room.players = [p for p in this_room.players if p.id != user.id]
            await self.db.commit()
            await self.db.refresh(this_room, attribute_names=['players'])
            return this_room.players
        else:
            return None

    async def get_room_members_id(self, room: GameRoom) -> List[int] | None:
        get_room = select(GameRoom).where(GameRoom.id == room.id).options(selectinload(GameRoom.players))
        room_res = await self.db.execute(get_room)
        this_room = room_res.scalar_one_or_none()
        list_ids = []
        if this_room is not None:
            for i in range(len(this_room.players)):
                list_ids.append(this_room.players[i].id)
            return list_ids

        return None

    @log_system("INFO")
    async def create_room(self, name: str, user_id: int) -> str:
        new_room = GameRoom(name=name, creator_id=user_id)
        self.db.add(new_room)
        await self.db.flush()
        new_room.invite_link = await self.create_invite_link(new_room.id)
        await self.db.commit()
        await self.db.refresh(new_room)
        return f"""
        Room name: {new_room.name}\n
        Room owner: {new_room.creator_id}
        Room invite link: {new_room.invite_link}
"""

    async def add_player_to_room(self, user: User, room: GameRoom) -> None:
        get_room = select(GameRoom).where(GameRoom.id == room.id)
        room_res = await self.db.execute(get_room)
        this_room = room_res.scalar_one_or_none()
        if this_room is not None:
            this_room.players.append(user)
            await self.db.commit()

    async def update_room_state(self, room_id: int, state: str) -> None:
        get_room = select(GameRoom).where(GameRoom.id == room_id)
        room_res = await self.db.execute(get_room)
        room = room_res.scalar_one_or_none()
        if room:
            room.state = state
            await self.db.commit()

    async def start_game(self, room_id: int) -> bool:
        room = await self.get_room_by_id(room_id)
        if not room or len(room.players) < 3:
            return False
        
        room.state = "running"
        room.day_count = 1
        await self.db.commit()
        return True

    async def get_players_count(self, room_id: int) -> int:
        room = await self.get_room_by_id(room_id)
        if room:
            return len(room.players)
        return 0

    async def resolve_night_phase(self, room_id: int) -> str:
        return self.game_engine.resolve_night() # type: ignore

    async def resolve_day_phase(self, room_id: int) -> str:
        return self.game_engine.resolve_day_voting() # type: ignore

    async def check_win_condition(self, room_id: int) -> str:
        return self.game_engine.check_victory() # type: ignore

    async def get_game_players_status(self, room_id: int):
        return self.game_engine.get_players_status() # type: ignore

    async def get_all_rooms(self) -> List[GameRoom] | None:
        get_rooms = select(GameRoom)
        rooms = await self.db.execute(get_rooms)
        if rooms is not None:
            return list(rooms.scalars().all())

        return None