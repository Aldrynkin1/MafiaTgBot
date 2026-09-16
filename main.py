import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

from aiogram import Bot, Dispatcher
from app.core.config import settings
from app.core.database import SessionLocal, init_db
from app.middlewares.db import DbSessionMiddleware
from app.handlers.router import router
from app.base.user.base_user_repo import AbstractUserRepository

async def on_startup_notify(bot: Bot):
    async with SessionLocal() as session:
        repo = AbstractUserRepository(session)
        users = await repo.get_all_users()
        
    for tg_id in users:
        try:
            await bot.send_message(chat_id=tg_id, text="Bot started.")
            await asyncio.sleep(0.05) 
        except Exception as e:
            print(f"Failed to notify user {tg_id}: {e}")
    print("Notifications sent!")

async def main():
    await init_db()
    
    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()

    dp.update.middleware(DbSessionMiddleware())
    dp.include_router(router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())