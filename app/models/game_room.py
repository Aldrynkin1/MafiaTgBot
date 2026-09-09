from typing import List, Dict, Optional
from sqlalchemy import String, Integer, BigInteger, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base

class GameRoom(Base):
    __tablename__ = 'game_rooms'

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    creator_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    invite_link: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    state: Mapped[str] = mapped_column(String(30), default="lobby")
    day_count: Mapped[int] = mapped_column(Integer, default=0)
    player_ids: Mapped[List[int]] = mapped_column(JSON, default=list)
    alive_ids: Mapped[List[int]] = mapped_column(JSON, default=list)
    # JSON - std(user.id) 
    roles: Mapped[Dict[str, str]] = mapped_column(JSON, default=dict)
    
    # Текущие голоса/действия этого раунда. Пример: {"12345": 67890}
    current_actions: Mapped[Dict[str, int]] = mapped_column(JSON, default=dict)
