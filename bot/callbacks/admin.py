"""Faqat administratorlar uchun buyruqlar."""

from telegram import Update
from telegram.ext import ContextTypes

from bot import messages
from bot.database.db import Database
from bot.settings import settings


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text(text=messages.UNKNOWN)
        return

    db: Database = context.bot_data["db"]
    counts = await db.count_users()
    await update.effective_message.reply_text(text=messages.STATS.format(**counts))