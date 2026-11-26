"""Hamma foydalanuvchilar uchun umumiy javoblar."""

from html import escape

from telegram import Update
from telegram.ext import ContextTypes

from bot import messages
from bot.callbacks.menus import show_main_menu
from bot.database.db import Database
from bot.keyboards import start_keyboard


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db: Database = context.bot_data["db"]
    name = escape(update.effective_user.first_name)
    user = await db.get_user(update.effective_user.id)

    if user is None:
        await update.effective_message.reply_text(
            text=messages.WELCOME.format(name=name),
            reply_markup=start_keyboard,
        )
    else:
        await show_main_menu(
            update.effective_message, user, messages.WELCOME_BACK.format(name=name)
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(text=messages.HELP)


async def coming_soon(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(text=messages.COMING_SOON)


async def unknown_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(text=messages.UNKNOWN)