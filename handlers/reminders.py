from aiogram import Router, types, F
from aiogram.filters import Command
from database import Database
from datetime import datetime

router = Router()
db = Database()

@router.message(F.text == "⏰ Напоминания")
async def show_reminders(message: types.Message):
    reminders = await db.get_upcoming_reminders(days=30)
    
    if not reminders:
        await message.answer("⏰ На данный момент нет активных напоминаний")
        return
    
    reminders_text = "⏰ Предстоящие дедлайны:\n\n"
    
    for reminder in reminders:
        deadline_date = datetime.strptime(reminder[3], '%Y-%m-%d %H:%M:%S')
        days_left = (deadline_date - datetime.now()).days
        
        if days_left == 0:
            time_left = "⏰ Сегодня!"
        elif days_left == 1:
            time_left = "🕐 Завтра"
        elif days_left < 0:
            time_left = "❌ Просрочено"
        else:
            time_left = f"📅 Осталось {days_left} дней"
        
        reminders_text += f"🎯 {reminder[1]}\n"
        reminders_text += f"📝 {reminder[2]}\n"
        reminders_text += f"📅 {deadline_date.strftime('%d.%m.%Y')} ({time_left})\n\n"
    
    await message.answer(reminders_text)