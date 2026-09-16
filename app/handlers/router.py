from aiogram import Router

from app.handlers.game_handlers import router as game_router

router = Router()

router.include_router(game_router)