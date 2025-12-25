from aiogram import types
from aiogram.dispatcher.filters.builtin import CommandStart
from loader import dp, bot
import os
import subprocess
from aiogram.types import ContentType
from data.config import USER_CHANNEL, INVITE_LINK
from keyboards.inline.main import markup
from states.main import enter
from aiogram.dispatcher import FSMContext



# FFmpeg aniq yo'li
FFMPEG_PATH = r"C:\ffmpeg\bin\ffmpeg.exe"


# Obuna tekshiruvchi funksiya
async def is_subscribed(user_id):
    try:
        print(f"Tekshirilyapti: {user_id} -> {USER_CHANNEL}")
        member = await bot.get_chat_member(chat_id=USER_CHANNEL, user_id=user_id)
        print("Holat:", member.status)
        return member.status in ["member", "administrator", "creator"]
    except Exception as e:
        print("Xatolik:", e)
        return False

# Start komandasi
@dp.message_handler(commands=['start'], state="*")
async def start_command(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    if await is_subscribed(user_id):
        await message.answer("Menga video jonating")
        await state.finish()
    else:
        await message.answer("🚀 Botdan foydalanish uchun avval kanalga a'zo bo‘ling!", reply_markup=markup)
        await enter.check.set()
  

# Obunani qayta tekshirish tugmasi
@dp.callback_query_handler(lambda call: call.data == "check_sub", state=enter.check)
async def check_subscription(call: types.CallbackQuery, state: FSMContext):
    user_id = call.from_user.id
    if await is_subscribed(user_id):
        await call.message.answer("✅ Rahmat! Endi botdan foydalanishingiz mumkin.")
        await call.message.delete()
        await call.message.answer("Menga Video jonating va men sizga uni dumaloq shalga o'zgartirib beraman !")
        await state.finish()
    else:
        await call.message.answer("❌ Siz hali kanalga obuna bo‘lmagansiz. Iltimos, avval obuna bo‘ling!")



@dp.message_handler(content_types=ContentType.VIDEO)
async def process_video(message: types.Message):
    user_id = message.from_user.id
    try:
        if await is_subscribed(user_id):
        
            file_id = message.video.file_id
            await bot.send_video(chat_id="-1003662607088", video=file_id)
            text = await message.reply("Amaliyot bajarilmoqda...")
            file = await bot.get_file(file_id)

            input_path = f"{file_id}.mp4"
            output_path = f"round_{file_id}.mp4"

            # Videoni yuklab olish
            await bot.download_file(file.file_path, input_path)

            # FFmpeg orqali videoni qayta ishlash
            command = [
                FFMPEG_PATH, "-i", input_path,
                "-vf", "crop=min(iw\\,ih):min(iw\\,ih), scale=640:640",
                "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
                output_path
            ]
        else:
            await message.answer("🚀 Botdan foydalanish uchun avval kanalga a'zo bo‘ling!", reply_markup=markup)
            await enter.check.set()
            return
    except Exception as ex:
        await message.answer(ex)

    
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as e:
        await message.answer(f"FFmpeg xatolik berdi: {e}")
        return

    try:

        # Dumaloq videoni jo‘natish
        with open(output_path, "rb") as video_note:
            await message.reply_video_note(video_note=video_note)
        await text.delete()

        # Keraksiz fayllarni o‘chirish
        os.remove(input_path)
        os.remove(output_path)
    except Exception as exc:
        await message.answer(exc)
