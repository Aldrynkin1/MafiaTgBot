from sqlalchemy import String, Boolean, BigInteger, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, TYPE_CHECKING

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.game_room import GameRoom

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    username: Mapped[str] = mapped_column(String(100))
    state: Mapped[str] = mapped_column(String(20), default="idle")  
    # idle / waiting / in_game
    banned: Mapped[bool] = mapped_column(Boolean, default=False)
    is_voted: Mapped[bool] = mapped_column(Boolean, default=False)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    role: Mapped[str] = mapped_column(String(50), default="innocent")
    # innocent, mafia, doctor, sheriff, whore, serial_killer
    is_alive: Mapped[bool] = mapped_column(Boolean, default=True)

    room_id: Mapped[Optional[int]] = mapped_column(ForeignKey('game_rooms.id'), nullable=True)
    room: Mapped["GameRoom"] = relationship(back_populates='players')