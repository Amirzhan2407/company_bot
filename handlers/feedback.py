from aiogram import Router, types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import Database
from keyboards.main import get_feedback_keyboard, get_rating_keyboard, get_training_keyboard, get_main_keyboard

router = Router()
db = Database()

class FeedbackStates(StatesGroup):
    waiting_for_feedback = State()
    waiting_for_training_note = State()

@router.message(F.text == "💬 Обратная связь")
async def start_feedback(message: types.Message):
    await message.answer(
        "💬 Форма обратной связи\n\n"
        "Выберите категорию или просто напишите ваше сообщение:",
        reply_markup=get_feedback_keyboard()
    )

@router.message(F.text.in_(["✅ Все отлично", "⚠️ Есть проблемы", "💡 Предложение", "📝 Другое"]))
async def handle_feedback_category(message: types.Message, state: FSMContext):
    feedback_type = message.text
    await state.update_data(feedback_type=feedback_type)
    
    if feedback_type == "✅ Все отлично":
        await message.answer("Отлично! Поставьте оценку:", reply_markup=get_rating_keyboard())
    else:
        await message.answer(
            f"Вы выбрали: {feedback_type}\n\nПожалуйста, опишите подробнее:",
            reply_markup=types.ReplyKeyboardRemove()
        )
        await state.set_state(FeedbackStates.waiting_for_feedback)

@router.callback_query(F.data.startswith("rating_"))
async def process_rating(callback: types.CallbackQuery, state: FSMContext):
    rating = int(callback.data.split("_")[1])
    data = await state.get_data()
    feedback_type = data.get('feedback_type', 'Рейтинг')
    
    # Сохраняем фидбек с рейтингом
    await db.add_feedback(
        user_id=callback.from_user.id,
        feedback_type=feedback_type,
        message=f"Оценка: {rating}/5",
        rating=rating
    )
    
    await callback.message.edit_text(f"✅ Спасибо за вашу оценку {rating}⭐!")
    await callback.message.answer("💬 Главное меню", reply_markup=get_main_keyboard())
    await state.clear()

@router.message(FeedbackStates.waiting_for_feedback)
async def process_feedback_message(message: types.Message, state: FSMContext):
    data = await state.get_data()
    feedback_type = data.get('feedback_type', 'Другое')
    
    # Сохраняем фидбек в базу
    await db.add_feedback(
        user_id=message.from_user.id,
        feedback_type=feedback_type,
        message=message.text
    )
    
    await message.answer("✅ Спасибо за ваш фидбек! Мы учтем ваше мнение.")
    await message.answer("💬 Главное меню", reply_markup=get_main_keyboard())
    await state.clear()

@router.message(F.text == "✅ Отметить обучение")
async def start_training_completion(message: types.Message):
    await message.answer(
        "✅ Отметка о прохождении обучения\n\n"
        "Выберите пройденное обучение или укажите другое:",
        reply_markup=get_training_keyboard()
    )

@router.message(F.text.startswith("✅ Обучение"))
async def handle_training_completion(message: types.Message, state: FSMContext):
    if message.text == "📝 Другое обучение":
        await message.answer(
            "Введите название пройденного обучения:",
            reply_markup=types.ReplyKeyboardRemove()
        )
        await state.set_state(FeedbackStates.waiting_for_training_note)
    else:
        training_name = message.text.replace("✅ ", "")
        
        # Сохраняем отметку о прохождении
        await db.add_training_completion(
            user_id=message.from_user.id,
            training_name=training_name
        )
        
        await message.answer(f"✅ Отлично! Обучение '{training_name}' отмечено как пройденное.")
        await message.answer("💬 Главное меню", reply_markup=get_main_keyboard())

@router.message(FeedbackStates.waiting_for_training_note)
async def process_custom_training(message: types.Message, state: FSMContext):
    training_name = message.text
    
    # Сохраняем отметку о прохождении
    await db.add_training_completion(
        user_id=message.from_user.id,
        training_name=training_name,
        notes="Пользовательское обучение"
    )
    
    await message.answer(f"✅ Отлично! Обучение '{training_name}' отмечено как пройденное.")
    await message.answer("💬 Главное меню", reply_markup=get_main_keyboard())
    await state.clear()

@router.message(F.text == "❌ Отмена")
async def cancel_feedback(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Действие отменено",
        reply_markup=get_main_keyboard()
    )