from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📢 Объявления"), KeyboardButton(text="⏰ Напоминания")],
            [KeyboardButton(text="💬 Обратная связь"), KeyboardButton(text="✅ Отметить обучение")],
            [KeyboardButton(text="📊 Статистика"), KeyboardButton(text="🆘 Помощь")]
        ],
        resize_keyboard=True
    )

def get_feedback_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Все отлично"), KeyboardButton(text="⚠️ Есть проблемы")],
            [KeyboardButton(text="💡 Предложение"), KeyboardButton(text="📝 Другое")],
            [KeyboardButton(text="❌ Отмена")]
        ],
        resize_keyboard=True
    )

def get_rating_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⭐", callback_data="rating_1"),
             InlineKeyboardButton(text="⭐⭐", callback_data="rating_2"),
             InlineKeyboardButton(text="⭐⭐⭐", callback_data="rating_3"),
             InlineKeyboardButton(text="⭐⭐⭐⭐", callback_data="rating_4"),
             InlineKeyboardButton(text="⭐⭐⭐⭐⭐", callback_data="rating_5")]
        ]
    )
    return keyboard

def get_admin_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📢 Создать рассылку"), KeyboardButton(text="⏰ Добавить напоминание")],
            [KeyboardButton(text="📊 Статистика"), KeyboardButton(text="👥 Пользователи")],
            [KeyboardButton(text="📋 История рассылок"), KeyboardButton(text="🔙 Главное меню")]
        ],
        resize_keyboard=True
    )

def get_training_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Обучение 1 пройдено"), KeyboardButton(text="✅ Обучение 2 пройдено")],
            [KeyboardButton(text="✅ Обучение 3 пройдено"), KeyboardButton(text="📝 Другое обучение")],
            [KeyboardButton(text="❌ Отмена")]
        ],
        resize_keyboard=True
    )