from pydantic import BaseModel, Field
from typing import Optional

class UserResponse(BaseModel):
    id: int
    tg_id: int
    name: str
    username: Optional[str] = None
    state: str = "idle"
    role: str = "innocent"
    is_alive: bool = True
    is_admin: bool = False

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    tg_id: int
    username: Optional[str] = None
    name: str

class UserUpdate(BaseModel):
    state: Optional[str] = None
    role: Optional[str] = None
    is_alive: Optional[bool] = None