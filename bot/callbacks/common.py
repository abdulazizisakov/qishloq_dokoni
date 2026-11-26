"""Hamma foydalanuvchilar uchun umumiy javoblar."""

from html import escape

from telegram import Update
from telegram.ext import ContextTypes

from bot import messages
from bot.keyboards import start_keyboard


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    name = escape(update.effective_user.first_name)
    await update.effective_message.reply_text(
        text=messages.WELCOME.format(name=name),
        reply_markup=start_keyboard,
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(text=messages.HELP)


async def coming_soon(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(text=messages.COMING_SOON)


async def unknown_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(text=messages.UNKNOWN)