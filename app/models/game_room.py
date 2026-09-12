from typing import List, Dict, Optional, TYPE_CHECKING
from sqlalchemy import String, Integer, BigInteger, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User

class GameRoom(Base):
    __tablename__ = 'game_rooms'

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    creator_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    invite_link: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    state: Mapped[str] = mapped_column(String(30), default="lobby")
    day_count: Mapped[int] = mapped_column(Integer, default=0)
    players: Mapped[List["User"]] = relationship(back_populates='room')
    alive_ids: Mapped[List[int]] = mapped_column(JSON, default=list)
    # JSON - std(user.id) 
    roles: Mapped[Dict[str, str]] = mapped_column(JSON, default=dict)
    
    current_actions: Mapped[Dict[str, int]] = mapped_column(JSON, default=dict)
