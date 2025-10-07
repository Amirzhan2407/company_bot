from aiogram import Router, types, F
from aiogram.filters import Command
from database import Database
from keyboards.main import get_main_keyboard

router = Router()
db = Database()

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    # Регистрируем пользователя
    await db.add_user(
        user_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )
    
    welcome_text = """
👋 Добро пожаловать в корпоративный бот компании!

📌 Возможности бота:
• 📢 Получать важные объявления
• ⏰ Напоминания о дедлайнах
• 💬 Оставлять обратную связь
• ✅ Отмечать пройденное обучение

Выберите действие в меню ниже 👇
    """
    
    await message.answer(welcome_text, reply_markup=get_main_keyboard())

@router.message(Command("help"))
async def cmd_help(message: types.Message):
    help_text = """
🆘 Помощь по боту:

📢 Объявления - просмотр последних объявлений
⏰ Напоминания - информация о дедлайнах
💬 Обратная связь - оставить отзыв или предложение
✅ Отметить обучение - подтвердить прохождение обучения
📊 Статистика - общая информация

Команды:
/start - начать работу
/help - помощь
/admin - панель администратора
    """
    await message.answer(help_text)

@router.message(F.text == "🔙 Главное меню")
async def main_menu(message: types.Message):
    await message.answer("Главное меню:", reply_markup=get_main_keyboard())