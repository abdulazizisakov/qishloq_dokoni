"""Faqat administratorlar uchun buyruqlar."""

import logging

from telegram import Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from bot import messages
from bot.constants import SHOP_APPROVED, SHOP_REJECTED
from bot.database.db import Database
from bot.keyboards import shop_menu
from bot.settings import settings

logger = logging.getLogger(__name__)


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text(text=messages.UNKNOWN)
        return

    db: Database = context.bot_data["db"]
    counts = await db.count_users()
    await update.effective_message.reply_text(text=messages.STATS.format(**counts))


async def shop_decision(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Admin "Tasdiqlash" yoki "Rad etish" tugmasini bosganda ishlaydi."""
    query = update.callback_query
    if not is_admin(update.effective_user.id):
        await query.answer()
        return

    # callback_data ko'rinishi: "shop:approve:123456"
    _, action, user_id_str = query.data.split(":")
    user_id = int(user_id_str)
    status = SHOP_APPROVED if action == "approve" else SHOP_REJECTED

    db: Database = context.bot_data["db"]
    if not await db.set_shop_status(user_id, status):
        await query.answer(text=messages.ADMIN_ALREADY_DECIDED, show_alert=True)
        return

    await query.answer()
    mark = (
        messages.ADMIN_DECISION_APPROVED
        if status == SHOP_APPROVED
        else messages.ADMIN_DECISION_REJECTED
    )
    await query.edit_message_text(text=query.message.text_html + mark)
    logger.info("Do'kon %s: %s (admin %s)", user_id, status, update.effective_user.id)

    try:
        if status == SHOP_APPROVED:
            await context.bot.send_message(
                chat_id=user_id, text=messages.SHOP_APPROVED_NOTICE, reply_markup=shop_menu
            )
        else:
            await context.bot.send_message(chat_id=user_id, text=messages.SHOP_REJECTED)
    except TelegramError:
        logger.warning("Do'konchiga qaror haqida xabar yuborilmadi: %s", user_id)