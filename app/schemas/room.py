from pydantic import BaseModel, Field

class RoomResponse(BaseModel):
    id: int
    name: str
    invite_link: str
    owner_id: int

    class Config:
        from_attributes = True