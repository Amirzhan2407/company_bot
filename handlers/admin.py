from aiogram import Router, types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import Database
from keyboards.main import get_admin_keyboard
from config import is_admin
from datetime import datetime
import re

router = Router()
db = Database()

class BroadcastStates(StatesGroup):
    waiting_for_title = State()
    waiting_for_message = State()

class ReminderStates(StatesGroup):
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_deadline = State()

@router.message(Command("admin"))
async def cmd_admin(message: types.Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ У вас нет прав администратора")
        return
    
    admin_text = """
🛠 Панель администратора

Выберите действие:
• 📢 Создать рассылку - отправить объявление всем пользователям
• ⏰ Добавить напоминание - создать дедлайн по обучению
• 📊 Статистика - просмотр статистики бота
• 👥 Пользователи - информация о пользователях
• 📋 История рассылок - просмотр отправленных рассылок
    """
    await message.answer(admin_text, reply_markup=get_admin_keyboard())

@router.message(F.text == "📊 Статистика")
async def show_stats(message: types.Message):
    if not is_admin(message.from_user.id):
        return
    
    user_count = await db.get_user_count()
    broadcasts = await db.get_broadcasts(limit=5)
    reminders = await db.get_upcoming_reminders(days=30)
    
    stats_text = f"""
📊 Статистика бота:

👥 Пользователей: {user_count}
📢 Рассылок отправлено: {len(broadcasts)}
⏰ Активных напоминаний: {len(reminders)}

Последние 5 рассылок:
"""
    
    for broadcast in broadcasts:
        status = "✅ Отправлено" if broadcast[4] else "⏳ В ожидании"
        stats_text += f"\n• {broadcast[1]} - {status}"
    
    await message.answer(stats_text)

@router.message(F.text == "📢 Создать рассылку")
async def start_broadcast(message: types.Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    
    await message.answer(
        "📢 Создание рассылки\n\nВведите заголовок объявления:",
        reply_markup=types.ReplyKeyboardRemove()
    )
    await state.set_state(BroadcastStates.waiting_for_title)

@router.message(BroadcastStates.waiting_for_title)
async def process_broadcast_title(message: types.Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer("Теперь введите текст объявления:")
    await state.set_state(BroadcastStates.waiting_for_message)

@router.message(BroadcastStates.waiting_for_message)
async def process_broadcast_message(message: types.Message, state: FSMContext):
    data = await state.get_data()
    title = data['title']
    broadcast_text = message.text
    
    # Сохраняем рассылку в базу
    broadcast_id = await db.add_broadcast(title, broadcast_text, message.from_user.id)
    
    # Формируем финальное сообщение
    final_text = f"""
📢 {title}

{broadcast_text}

---
Рассылка #{broadcast_id}
Отправлено: {datetime.now().strftime('%d.%m.%Y %H:%M')}
    """
    
    await message.answer("✅ Рассылка создана! Текст:\n" + final_text)
    await message.answer("🛠 Панель администратора", reply_markup=get_admin_keyboard())
    await state.clear()

@router.message(F.text == "⏰ Добавить напоминание")
async def start_reminder(message: types.Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    
    await message.answer(
        "⏰ Создание напоминания\n\nВведите название обучения:",
        reply_markup=types.ReplyKeyboardRemove()
    )
    await state.set_state(ReminderStates.waiting_for_title)

@router.message(ReminderStates.waiting_for_title)
async def process_reminder_title(message: types.Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer("Введите описание обучения:")
    await state.set_state(ReminderStates.waiting_for_description)

@router.message(ReminderStates.waiting_for_description)
async def process_reminder_description(message: types.Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("Введите дедлайн в формате ДД.ММ.ГГГГ (например, 25.12.2024):")
    await state.set_state(ReminderStates.waiting_for_deadline)

@router.message(ReminderStates.waiting_for_deadline)
async def process_reminder_deadline(message: types.Message, state: FSMContext):
    date_pattern = r'^\d{2}\.\d{2}\.\d{4}$'
    if not re.match(date_pattern, message.text):
        await message.answer("❌ Неверный формат даты. Используйте ДД.ММ.ГГГГ:")
        return
    
    try:
        deadline_date = datetime.strptime(message.text, '%d.%m.%Y')
        if deadline_date < datetime.now():
            await message.answer("❌ Дата не может быть в прошлом. Введите корректную дату:")
            return
    except ValueError:
        await message.answer("❌ Неверная дата. Используйте ДД.ММ.ГГГГ:")
        return
    
    data = await state.get_data()
    
    # Сохраняем напоминание в базу
    reminder_id = await db.add_reminder(
        title=data['title'],
        description=data['description'],
        deadline_date=deadline_date
    )
    
    reminder_text = f"""
⏰ Напоминание создано!

🎯 {data['title']}
📝 {data['description']}
📅 Дедлайн: {deadline_date.strftime('%d.%m.%Y')}

ID: #{reminder_id}
    """
    
    await message.answer(reminder_text)
    await message.answer("🛠 Панель администратора", reply_markup=get_admin_keyboard())
    await state.clear()

@router.message(F.text == "👥 Пользователи")
async def show_users(message: types.Message):
    if not is_admin(message.from_user.id):
        return
    
    user_count = await db.get_user_count()
    await message.answer(f"👥 Всего пользователей в системе: {user_count}")

@router.message(F.text == "📋 История рассылок")
async def show_broadcasts_history(message: types.Message):
    if not is_admin(message.from_user.id):
        return
    
    broadcasts = await db.get_broadcasts(limit=10)
    
    if not broadcasts:
        await message.answer("📋 История рассылок пуста")
        return
    
    history_text = "📋 Последние 10 рассылок:\n\n"
    
    for broadcast in broadcasts:
        status = "✅" if broadcast[4] else "⏳"
        date = datetime.strptime(broadcast[3], '%Y-%m-%d %H:%M:%S').strftime('%d.%m.%Y')
        history_text += f"{status} {broadcast[1]} ({date})\n"
    
    await message.answer(history_text)