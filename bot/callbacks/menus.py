"""Foydalanuvchiga uning holatiga mos menyuni ko'rsatish."""

import aiosqlite
from telegram import Message

from bot import messages
from bot.constants import ROLE_CUSTOMER, SHOP_APPROVED, SHOP_PENDING
from bot.keyboards import customer_menu, shop_menu


async def show_main_menu(message: Message, user: aiosqlite.Row, text: str) -> None:
    """Ro'yxatdan o'tgan foydalanuvchiga roliga mos menyuni yuboradi."""
    if user["role"] == ROLE_CUSTOMER:
        await message.reply_text(text=text, reply_markup=customer_menu)
    elif user["shop_status"] == SHOP_APPROVED:
        await message.reply_text(text=text, reply_markup=shop_menu)
    elif user["shop_status"] == SHOP_PENDING:
        await message.reply_text(text=messages.SHOP_PENDING, reply_markup=None)
    else:
        await message.reply_text(text=messages.SHOP_REJECTED, reply_markup=None)