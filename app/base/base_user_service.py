from sqlalchemy import select
from app.base.base_user_repo import AbstractUserRepository


class AbstractUserService:
    def __init__(self, db):
        self.db = db
        self.user_repo = AbstractUserRepository(db)
