import asyncio
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from decouple import config

# Bot token va guruh ID (o'zgartiring)
TOKEN = config('BOT_TOKEN')
GROUP_ID =  config('GROUP_ID', cast=int) # Guruh ID sini shu yerga qo'ying

# MemoryStorage yaratamiz
storage = MemoryStorage()
bot = Bot(token=TOKEN)
dp = Dispatcher(storage=storage)

# Foydalanuvchi ma'lumotlarini saqlash uchun State-lar
class Registration(StatesGroup):
    fullname = State()
    phone = State()
    course = State()
    branch = State()
    days = State()
    times = State()

# /start buyrug'ini qabul qilish
@dp.message(Command("start"))
async def start_registration(message: types.Message, state: FSMContext):
    await message.answer("👋 Assalomu alaykum!\n \n"
                         "Registon o'quv markazining qabul botiga xush kelibsiz.\n"
                         "Ism va familiyangizni kiriting:")
    await state.set_state(Registration.fullname)

# Foydalanuvchi ismini qabul qilish
@dp.message(Registration.fullname)
async def process_fullname(message: types.Message, state: FSMContext):
    await state.update_data(fullname=message.text)

    phone_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📞 Telefon raqamni yuborish", request_contact=True)]
        ],
        resize_keyboard=True
    )

    await message.answer("Telefon raqamingizni kiriting yoki pastdagi tugmani bosing:", reply_markup=phone_kb)
    await state.set_state(Registration.phone)

# Telefon raqamni qabul qilish
@dp.message(Registration.phone)
async def process_phone(message: types.Message, state: FSMContext):
    if message.contact:
        phone_number = message.contact.phone_number
    else:
        phone_number = message.text

    await state.update_data(phone=phone_number)

    courses_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🇬🇧 IELTS"), KeyboardButton(text="🇬🇧 Ingliz tili kurslari")],
            [KeyboardButton(text="🇬🇧 CEFR"), KeyboardButton(text="Turk tili")],
            [KeyboardButton(text="🇰🇷 Koreys tili"),KeyboardButton(text="🇷🇺 Rus tili")],
            [KeyboardButton(text="🇷🇺 Abituriyent fanlari"),KeyboardButton(text="🙇🏼‍♂️Kids guruhlar")],
        ],
        resize_keyboard=True
    )

    await message.answer("Iltimos, o'qimoqchi bo'lgan kursingizni tanlang:", reply_markup=courses_kb)
    await state.set_state(Registration.course)

# Kursni qabul qilish
@dp.message(Registration.course)
async def process_course(message: types.Message, state: FSMContext):
    await state.update_data(course=message.text)

    branches_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Farg'ona (Ziyorat mehmonxonasi oldida)"), KeyboardButton(text="Bag'dod")],
            [KeyboardButton(text="Dang'ara"), KeyboardButton(text="Qo'qon")]
        ],
        resize_keyboard=True
    )
    await message.answer("Qaysi filialimizda o‘qimoqchisiz?", reply_markup=branches_kb)
    await state.set_state(Registration.branch)

# Filialni qabul qilish
@dp.message(Registration.branch)
async def process_branch(message: types.Message, state: FSMContext):
    await state.update_data(branch=message.text)

    days_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Dushanba, Chorshanba, Juma")],
            [KeyboardButton(text="Seshanba, Payshanba, Shanba")]

        ],
        resize_keyboard=True
    )


    await message.answer("Qaysi kunda darslarga qatnashmoqchisiz?", reply_markup=days_kb)
    await state.set_state(Registration.days)

# Kunlarni qabul qilish va ma'lumotni guruhga yuborish
@dp.message(Registration.days)
async def process_days(message: types.Message, state: FSMContext):
    user_data = await state.get_data()
    user_info = f"""
🔔 Yangi ro‘yxatdan o‘tgan lid:-
Ismi: {user_data.get('fullname', 'Noma’lum')}
Telefon raqami: {user_data.get('phone', 'Noma’lum')}
Telegram username: {f"@{message.from_user.username}" if message.from_user.username else "Mavjud emas"}
Kurs: {user_data.get('course', 'Noma’lum')}
Filial: {user_data.get('branch', 'Noma’lum')}
Kunlar: {message.text}
"""
    # Guruhga yuborish
    await bot.send_message(GROUP_ID, user_info)

    # Foydalanuvchiga javob
    await message.answer("Ma'lumotlaringiz qabul qilindi! Tez orada menejerlarimiz siz bilan bog‘lanishadi ✅\n\n"
                         "Bizni ijtimoiy tarmoqlarda kuzatib boring: \n\n"
                         "Telegram sahifamiz:👉 @registan_fergana\n \n"
                         "Instagram sahifamiz: 👉 instagram.com/registan_fergana\n \n"
                         "YouTube sahifamiz: 👉 youtube.com/@registan_fergana", reply_markup=types.ReplyKeyboardRemove())

    # State ni tozalash
    await state.clear()

# Botni ishga tushirish
async def main():
    await dp.start_polling(bot)
    await bot.delete_webhook(drop_pending_updates=True)

if __name__ == "__main__":
    asyncio.run(main())
