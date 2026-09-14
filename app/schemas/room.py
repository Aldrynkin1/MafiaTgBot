from pydantic import BaseModel, Field
from typing import Optional, List
from app.schemas.user import UserResponse

class RoomResponse(BaseModel):
    id: int
    name: str
    invite_link: Optional[str] = None
    creator_id: int
    state: str = "lobby"
    day_count: int = 0
    players: List[UserResponse] = []

    class Config:
        from_attributes = True

class RoomCreate(BaseModel):
    name: str
    creator_id: int

class RoomUpdate(BaseModel):
    state: Optional[str] = None
    day_count: Optional[int] = None