"""Do'konchi uchun: "📢 Bozorga boraman" — yaqin atrofdagi aholiga e'lon."""

import asyncio
import logging
from html import escape

from telegram import Bot, Update
from telegram.error import Forbidden, RetryAfter, TelegramError
from telegram.ext import ContextTypes

from bot import messages
from bot.callbacks.shop import get_active_shop
from bot.constants import ANNOUNCE_COOLDOWN_HOURS
from bot.database.db import Database
from bot.keyboards import announce_keyboard
from bot.services.geo import bounding_box, nearest_within

logger = logging.getLogger(__name__)

# Telegram sekundiga ~30 tadan ko'p xabarga ruxsat bermaydi; har xabardan keyin kichik pauza
SEND_DELAY_SECONDS = 0.05
MAX_RECIPIENTS = 5000


async def find_recipients(db: Database, shop) -> list[int]:
    """Do'kon radiusidagi aholining Telegram ID lari."""
    candidates = await db.get_customers_in_box(
        *bounding_box(shop["latitude"], shop["longitude"], shop["radius_km"])
    )
    nearby = nearest_within(
        shop["latitude"], shop["longitude"], candidates, shop["radius_km"], limit=MAX_RECIPIENTS
    )
    return [row["user_id"] for row, _ in nearby if row["user_id"] != shop["user_id"]]


def announcement_text(shop) -> str:
    return messages.ANNOUNCE_TO_CUSTOMER.format(shop_name=escape(shop["shop_name"]))


async def show_announce_preview(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    shop = await get_active_shop(update, context)
    if shop is None:
        await update.effective_message.reply_text(text=messages.SHOP_ONLY)
        return

    db: Database = context.bot_data["db"]
    recipients = await find_recipients(db, shop)
    radius = f"{shop['radius_km']:g}"
    if not recipients:
        await update.effective_message.reply_text(
            text=messages.ANNOUNCE_NO_CUSTOMERS.format(radius=radius)
        )
        return

    await update.effective_message.reply_text(
        text=messages.ANNOUNCE_PREVIEW.format(
            radius=radius, count=len(recipients), text=announcement_text(shop)
        ),
        reply_markup=announce_keyboard,
    )


async def send_one(bot: Bot, chat_id: int, text: str) -> bool:
    """Bitta xabar. Telegram "kuting" desa, kutib bir marta qayta urinadi."""
    try:
        await bot.send_message(chat_id=chat_id, text=text)
        return True
    except RetryAfter as error:
        await asyncio.sleep(error.retry_after)
        try:
            await bot.send_message(chat_id=chat_id, text=text)
            return True
        except TelegramError:
            return False
    except Forbidden:
        # foydalanuvchi botni bloklagan yoki o'chirib yuborgan
        return False
    except TelegramError:
        logger.warning("E'lon yuborilmadi: %s", chat_id)
        return False


async def broadcast(bot: Bot, shop_id: int, recipients: list[int], text: str) -> None:
    """E'lonni hammaga yuboradi va oxirida do'konchiga natijani aytadi."""
    sent = failed = 0
    for chat_id in recipients:
        if await send_one(bot, chat_id, text):
            sent += 1
        else:
            failed += 1
        await asyncio.sleep(SEND_DELAY_SECONDS)

    logger.info("E'lon (do'konchi %s): %s yuborildi, %s xato", shop_id, sent, failed)
    failed_part = messages.ANNOUNCE_FAILED_PART.format(count=failed) if failed else ""
    try:
        await bot.send_message(
            chat_id=shop_id, text=messages.ANNOUNCE_DONE.format(sent=sent, failed=failed_part)
        )
    except TelegramError:
        logger.warning("Do'konchiga e'lon natijasi yuborilmadi: %s", shop_id)


async def announce_decision(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """E'lon ostidagi "📢 Ha, yuborilsin" / "❌ Yo'q" tugmalari."""
    query = update.callback_query
    shop = await get_active_shop(update, context)
    if shop is None:
        await query.answer(text=messages.SHOP_ONLY, show_alert=True)
        return

    if query.data.endswith(":cancel"):
        await query.answer()
        await query.edit_message_text(text=query.message.text_html + messages.ANNOUNCE_CANCELLED)
        return

    db: Database = context.bot_data["db"]
    if not await db.claim_announcement(shop["user_id"], ANNOUNCE_COOLDOWN_HOURS):
        await query.answer(
            text=messages.ANNOUNCE_TOO_SOON.format(hours=ANNOUNCE_COOLDOWN_HOURS), show_alert=True
        )
        await query.edit_message_reply_markup(reply_markup=None)
        return

    await query.answer()
    await query.edit_message_text(text=query.message.text_html + messages.ANNOUNCE_SENDING)

    # ro'yxat qaytadan olinadi: shu orada yangi aholi qo'shilgan bo'lishi mumkin
    recipients = await find_recipients(db, shop)
    # Yuborish fonda ketadi: 500 kishiga yuborish ~25 soniya oladi, bu vaqtda bot boshqalarga
    # ham javob berishda davom etishi kerak.
    context.application.create_task(
        broadcast(context.bot, shop["user_id"], recipients, announcement_text(shop)),
        update=update,
    )