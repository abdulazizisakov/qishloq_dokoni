"""Do'konchi uchun: "⚙️ Sozlamalar" — buyurtmalar radiusi va ustama."""

import logging

from telegram import Update
from telegram.ext import ContextTypes

from bot import messages
from bot.callbacks.shop import get_active_shop
from bot.constants import MARKUP_OPTIONS, RADIUS_OPTIONS
from bot.database.db import Database
from bot.keyboards import CB_SET_RADIUS, shop_settings_keyboard

logger = logging.getLogger(__name__)


def settings_text(shop) -> str:
    return messages.SHOP_SETTINGS.format(
        radius=f"{shop['radius_km']:g}", markup=f"{shop['markup_percent']:g}"
    )


async def show_shop_settings(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    shop = await get_active_shop(update, context)
    if shop is None:
        await update.effective_message.reply_text(text=messages.SHOP_ONLY)
        return

    await update.effective_message.reply_text(
        text=settings_text(shop),
        reply_markup=shop_settings_keyboard(shop["radius_km"], shop["markup_percent"]),
    )


async def change_setting(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Radius yoki ustama tugmasi: set_radius:<km> yoki set_markup:<foiz>."""
    query = update.callback_query
    shop = await get_active_shop(update, context)
    if shop is None:
        await query.answer(text=messages.SHOP_ONLY, show_alert=True)
        return

    kind, value_str = query.data.split(":")
    value = int(value_str)
    is_radius = kind == CB_SET_RADIUS
    options = RADIUS_OPTIONS if is_radius else MARKUP_OPTIONS
    current = shop["radius_km"] if is_radius else shop["markup_percent"]

    # ro'yxatda yo'q qiymat (soxta tugma) yoki o'zgarish yo'q bo'lsa, hech narsa qilmaymiz
    if value not in options or value == current:
        await query.answer()
        return

    db: Database = context.bot_data["db"]
    if is_radius:
        await db.set_radius(shop["user_id"], value)
    else:
        await db.set_markup(shop["user_id"], value)
    logger.info("Do'konchi %s: %s = %s", shop["user_id"], kind, value)

    await query.answer(text=messages.SETTING_SAVED)
    shop = await db.get_user(shop["user_id"])
    await query.edit_message_text(
        text=settings_text(shop),
        reply_markup=shop_settings_keyboard(shop["radius_km"], shop["markup_percent"]),
    )