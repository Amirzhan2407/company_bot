import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from config import BOT_TOKEN
from database import Database
from scheduler import setup_scheduler

# Импортируем роутеры
from handlers.start import router as start_router
from handlers.admin import router as admin_router
from handlers.broadcasts import router as broadcasts_router
from handlers.reminders import router as reminders_router
from handlers.feedback import router as feedback_router

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
db = Database()

# Регистрация всех роутеров
dp.include_router(start_router)
dp.include_router(admin_router)
dp.include_router(broadcasts_router)
dp.include_router(reminders_router)
dp.include_router(feedback_router)

async def on_startup():
    """Действия при запуске бота"""
    await db.init_db()
    logger.info("База данных инициализирована")
    
    # Запуск планировщика задач
    setup_scheduler()
    logger.info("Планировщик задач запущен")
    
    # Получаем информацию о боте
    bot_info = await bot.get_me()
    logger.info(f"Бот @{bot_info.username} успешно запущен!")

async def on_shutdown():
    """Действия при остановке бота"""
    logger.info("Бот останавливается...")
    await bot.session.close()

async def main():
    """Основная функция запуска бота"""
    await on_startup()
    
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Ошибка при работе бота: {e}")
    finally:
        await on_shutdown()

if __name__ == "__main__":
    asyncio.run(main())