from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from data.config import INVITE_LINK



markup = InlineKeyboardMarkup()
btn_sub = InlineKeyboardButton("➕ Obuna bo‘lish", url=f"https://t.me/{INVITE_LINK}")
check_btn = InlineKeyboardButton("🔄 Obunani tekshirish", callback_data="check_sub")
markup.add(btn_sub) 
markup.add(check_btn)
