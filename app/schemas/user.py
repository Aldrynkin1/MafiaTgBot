from pydantic import BaseModel, Field

class UserResponse(BaseModel):
    id: int
    username: str

    class Config:
        from_attributes = True