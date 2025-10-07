import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import aiosqlite  # ← ДОБАВЬ ЭТУ СТРОКУ
from datetime import datetime, timedelta
from database import Database
from config import BOT_TOKEN
from aiogram import Bot

bot = Bot(token=BOT_TOKEN)
db = Database()
scheduler = AsyncIOScheduler()

async def send_daily_reminders():
    """Ежедневная проверка и отправка напоминаний"""
    reminders = await db.get_upcoming_reminders(days=1)
    
    if not reminders:
        return
    
    users = await db.get_all_users()
    
    for reminder in reminders:
        deadline_date = datetime.strptime(reminder[3], '%Y-%m-%d %H:%M:%S')
        days_left = (deadline_date - datetime.now()).days
        
        if days_left <= 1:  # Напоминаем за 1 день и в день дедлайна
            reminder_text = f"""
⏰ СРОЧНОЕ НАПОМИНАНИЕ!

🎯 {reminder[1]}
📝 {reminder[2]}
            
"""
            if days_left == 0:
                reminder_text += "📅 Дедлайн: СЕГОДНЯ!"
            elif days_left == 1:
                reminder_text += "📅 Дедлайн: ЗАВТРА!"
            
            # Рассылаем всем пользователям
            for user_id in users:
                try:
                    await bot.send_message(user_id, reminder_text)
                    await asyncio.sleep(0.1)  # Задержка чтобы не превысить лимиты Telegram
                except Exception as e:
                    print(f"Не удалось отправить напоминание пользователю {user_id}: {e}")

async def send_broadcasts():
    """Отправка неотправленных рассылок"""
    async with aiosqlite.connect(db.db_path) as conn:
        cursor = await conn.execute(
            'SELECT id, title, message FROM broadcasts WHERE is_sent = FALSE'
        )
        unsent_broadcasts = await cursor.fetchall()
        
        if not unsent_broadcasts:
            return
        
        users = await db.get_all_users()
        
        for broadcast in unsent_broadcasts:
            broadcast_id, title, message = broadcast
            broadcast_text = f"""
📢 {title}

{message}

---
Отправлено: {datetime.now().strftime('%d.%m.%Y %H:%M')}
            """
            
            # Рассылаем всем пользователям
            success_count = 0
            for user_id in users:
                try:
                    await bot.send_message(user_id, broadcast_text)
                    success_count += 1
                    await asyncio.sleep(0.1)
                except Exception as e:
                    print(f"Не удалось отправить рассылку пользователю {user_id}: {e}")
            
            # Помечаем рассылку как отправленную
            await conn.execute(
                'UPDATE broadcasts SET is_sent = TRUE WHERE id = ?',
                (broadcast_id,)
            )
            await conn.commit()
            
            print(f"Рассылка #{broadcast_id} отправлена {success_count} пользователям")

def setup_scheduler():
    """Настройка планировщика задач"""
    # Ежедневная проверка напоминаний в 9:00
    scheduler.add_job(
        send_daily_reminders,
        CronTrigger(hour=9, minute=0),
        id='daily_reminders'
    )
    
    # Проверка рассылок каждые 30 минут
    scheduler.add_job(
        send_broadcasts,
        'interval',
        minutes=30,
        id='broadcasts_check'
    )
    
    scheduler.start()
    print("Планировщик задач запущен")  