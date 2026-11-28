"""Do'konchi uchun: "⚙️ Sozlamalar" — radius, ustama va avans kartasi."""

import logging
import warnings
from html import escape

from telegram import Update
from telegram.ext import (
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)
from telegram.warnings import PTBUserWarning

from bot import messages
from bot.callbacks.common import start
from bot.callbacks.shop import get_active_shop
from bot.constants import CARD_HOLDER_MAX, CARD_HOLDER_MIN, MARKUP_OPTIONS, RADIUS_OPTIONS
from bot.database.db import Database
from bot.keyboards import (
    BTN_CANCEL,
    CB_SET_CARD,
    CB_SET_RADIUS,
    cancel_keyboard,
    shop_menu,
    shop_settings_keyboard,
)
from bot.services.card import mask_card, parse_card_number
from bot.utils.telegram import safe_reply

logger = logging.getLogger(__name__)

# karta kiritish suhbati bosqichlari
CARD_NUMBER, CARD_HOLDER = range(40, 42)


def settings_text(shop) -> str:
    if shop["card_number"]:
        card = messages.CARD_SHORT.format(
            masked=mask_card(shop["card_number"]), holder=escape(shop["card_holder"] or "")
        )
    else:
        card = messages.CARD_NOT_SET
    return messages.SHOP_SETTINGS.format(
        radius=f"{shop['radius_km']:g}", markup=f"{shop['markup_percent']:g}", card=card
    )


def settings_keyboard(shop):
    return shop_settings_keyboard(
        shop["radius_km"], shop["markup_percent"], has_card=bool(shop["card_number"])
    )


async def show_shop_settings(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    shop = await get_active_shop(update, context)
    if shop is None:
        await update.effective_message.reply_text(text=messages.SHOP_ONLY)
        return

    await update.effective_message.reply_text(
        text=settings_text(shop), reply_markup=settings_keyboard(shop)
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
    await query.edit_message_text(text=settings_text(shop), reply_markup=settings_keyboard(shop))


async def clear_card(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """ "🗑 Kartani o'chirish" tugmasi."""
    query = update.callback_query
    shop = await get_active_shop(update, context)
    if shop is None:
        await query.answer(text=messages.SHOP_ONLY, show_alert=True)
        return
    if not shop["card_number"]:
        await query.answer()
        return

    db: Database = context.bot_data["db"]
    await db.set_card(shop["user_id"], None, None)
    await query.answer(text=messages.CARD_REMOVED)
    shop = await db.get_user(shop["user_id"])
    await query.edit_message_text(text=settings_text(shop), reply_markup=settings_keyboard(shop))


# ---------- karta kiritish suhbati ----------


async def ask_card_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """ "💳 Karta raqami" tugmasi."""
    query = update.callback_query
    if await get_active_shop(update, context) is None:
        await query.answer(text=messages.SHOP_ONLY, show_alert=True)
        return ConversationHandler.END

    await query.answer()
    await safe_reply(update, text=messages.ASK_CARD_NUMBER, reply_markup=cancel_keyboard)
    return CARD_NUMBER


async def receive_card_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    number = parse_card_number(update.effective_message.text)
    if number is None:
        await safe_reply(update, text=messages.CARD_NUMBER_INVALID)
        return CARD_NUMBER

    context.user_data["card_number"] = number
    await safe_reply(update, text=messages.ASK_CARD_HOLDER)
    return CARD_HOLDER


async def receive_card_holder(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    holder = " ".join(update.effective_message.text.split())
    if not CARD_HOLDER_MIN <= len(holder) <= CARD_HOLDER_MAX:
        await safe_reply(
            update,
            text=messages.CARD_HOLDER_INVALID.format(min=CARD_HOLDER_MIN, max=CARD_HOLDER_MAX),
        )
        return CARD_HOLDER

    number = context.user_data.pop("card_number")
    db: Database = context.bot_data["db"]
    await db.set_card(update.effective_user.id, number, holder)
    logger.info("Do'konchi %s karta kiritdi", update.effective_user.id)  # raqam logga yozilmaydi

    await safe_reply(
        update,
        text=messages.CARD_SAVED.format(masked=mask_card(number), holder=escape(holder)),
        reply_markup=shop_menu,
    )
    return ConversationHandler.END


async def cancel_card(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.pop("card_number", None)
    await safe_reply(update, text=messages.CANCELLED, reply_markup=shop_menu)
    return ConversationHandler.END


async def restart(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.pop("card_number", None)
    await start(update, context)
    return ConversationHandler.END


def build_card_handler() -> ConversationHandler:
    text_input = filters.TEXT & ~filters.COMMAND & ~filters.Text([BTN_CANCEL])

    # suhbat inline tugmadan boshlanadi; "per_message" ogohlantirishi bu holatda kutilgan
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=".*per_message.*", category=PTBUserWarning)
        return ConversationHandler(
            entry_points=[
                CallbackQueryHandler(callback=ask_card_number, pattern=rf"^{CB_SET_CARD}$")
            ],
            states={
                CARD_NUMBER: [MessageHandler(filters=text_input, callback=receive_card_number)],
                CARD_HOLDER: [MessageHandler(filters=text_input, callback=receive_card_holder)],
            },
            fallbacks=[
                MessageHandler(filters=filters.Text([BTN_CANCEL]), callback=cancel_card),
                CommandHandler(command="cancel", callback=cancel_card),
                CommandHandler(command="start", callback=restart),
            ],
            name="card",
            persistent=True,
        )