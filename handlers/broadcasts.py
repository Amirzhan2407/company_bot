from aiogram import Router, types, F
from aiogram.filters import Command
from database import Database
from keyboards.main import get_main_keyboard

router = Router()
db = Database()

@router.message(F.text == "📢 Объявления")
async def show_broadcasts(message: types.Message):
    broadcasts = await db.get_broadcasts(limit=5)
    
    if not broadcasts:
        await message.answer("📢 На данный момент нет активных объявлений")
        return
    
    broadcasts_text = "📢 Последние объявления:\n\n"
    
    for broadcast in broadcasts[:3]:  # Показываем только 3 последних
        date = broadcast[3].split()[0] if isinstance(broadcast[3], str) else broadcast[3]
        broadcasts_text += f"📌 {broadcast[1]}\n{broadcast[2]}\n📅 {date}\n\n"
    
    await message.answer(broadcasts_text)