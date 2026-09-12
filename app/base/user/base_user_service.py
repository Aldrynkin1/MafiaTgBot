from app.base.user.base_user_repo import AbstractUserRepository
from app.models.user import User


class AbstractUserService:
    def __init__(self, db):
        self.db = db
        self.user_repo = AbstractUserRepository(db)

    async def get_user_by_id(self, user_id: int) -> User | None:
        user = self.user_repo.get_user_by_id(user_id)

        if user is not None:
            return user

        return None

    async def get_user_by_name(self, user_name: str | None) -> User | None:
        user = self.user_repo.get_user_by_username(user_name)

        if user is not None:
            return user

        return None
