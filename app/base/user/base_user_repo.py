from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.models.game_room import GameRoom
from app.models.user import User
from app import mafia_engine

class AbstractUserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.mafia_engine = mafia_engine.MafiaLogic()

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

    async def get_user_by_tg_id(self, tg_id: int) -> User | None:
        query = select(User).where(User.tg_id == tg_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def update_user_role(self, user_id: int, role: str) -> None:
        res = await self.db.execute(select(User).where(User.id == user_id))
        user = res.scalar_one_or_none()
        if user:
            user.role = role
            await self.db.commit()

    async def set_user_alive(self, user_id: int, is_alive: bool) -> None:
        res = await self.db.execute(select(User).where(User.id == user_id))
        user = res.scalar_one_or_none()
        if user:
            user.is_alive = is_alive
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

    async def update_game_status(self, user_id: int, role: str | None, is_alive: bool, room_id: int | None) -> None:
        res = await self.db.execute(select(User).where(User.id == user_id))
        user = res.scalar_one_or_none()
        if user:
            if role is not None:
                user.role = role
            user.is_alive = is_alive
            user.room_id = room_id
            await self.db.commit()

    async def user_move(self, user_id: int, target_id: int | None) -> None:
        res = await self.db.execute(select(User).where(User.id == user_id))
        user = res.scalar_one_or_none()
        
        if not user or not target_id:
            return
            
        if not user.is_alive:
            return 

        role = user.role.lower() if user.role else ""

        match role:
            case "mafia":
                self.mafia_engine.vote_mafia(str(user_id), str(target_id)) #type: ignore
                    
            case "doctor":
                self.mafia_engine.vote_doctor(str(user_id), str(target_id)) #type: ignore
                    
            case "innocent":
                self.mafia_engine.vote_day(str(user_id), str(target_id)) #type: ignore
                    
            case "sheriff":
                self.mafia_engine.vote_sheriff(str(user_id), str(target_id), "check") #type: ignore

            case "whore":
                target_user = await self.get_user_by_id(target_id)
                if target_user:
                    self.mafia_engine.vote_whore(str(user_id), str(target_id), target_user.username or "unknown") #type: ignore