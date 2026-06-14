import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Update
from aiogram.dispatcher.middlewares.base import BaseMiddleware
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from config import config
from handlers import start, menu, subscription, purchase, referral, support

logging.basicConfig(level=logging.INFO)

class DbSessionMiddleware(BaseMiddleware):
    def __init__(self, session_pool):
        super().__init__()
        self.session_pool = session_pool

    async def __call__(self, handler, event: Update, data: dict):
        async with self.session_pool() as session:
            data['session'] = session
            return await handler(event, data)

async def main():
    bot = Bot(token=config.bot_token)
    dp = Dispatcher(storage=MemoryStorage())
    
    engine = create_async_engine(config.database_url, echo=False)
    session_pool = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    dp.update.middleware(DbSessionMiddleware(session_pool))
    
    dp.include_router(start.router)
    dp.include_router(menu.router)
    dp.include_router(subscription.router)
    dp.include_router(purchase.router)
    dp.include_router(referral.router)
    dp.include_router(support.router)
    
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped!")