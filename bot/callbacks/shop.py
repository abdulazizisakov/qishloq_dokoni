"""Do'konchi uchun: yangi buyurtmalar, qabul qilish va bozor ro'yxati."""

import logging
from html import escape

import aiosqlite
from telegram import Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from bot import messages
from bot.constants import ORDER_PENDING, ROLE_SHOP_OWNER, SHOP_APPROVED
from bot.database.db import Database
from bot.keyboards import order_accept_keyboard
from bot.services.geo import bounding_box, haversine, nearest_within
from bot.services.pricing import format_quantity, format_som
from bot.services.shopping_list import build_shopping_list
from bot.utils.text import split_message

logger = logging.getLogger(__name__)

MAX_INCOMING_SHOWN = 10


async def get_active_shop(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> aiosqlite.Row | None:
    """Foydalanuvchi tasdiqlangan do'konchi bo'lsa, uning yozuvini qaytaradi."""
    db: Database = context.bot_data["db"]
    user = await db.get_user(update.effective_user.id)
    if user is None or user["role"] != ROLE_SHOP_OWNER or user["shop_status"] != SHOP_APPROVED:
        return None
    return user


def format_items(items: list[aiosqlite.Row]) -> str:
    return "\n".join(
        messages.ORDER_ITEM_LINE.format(
            product=escape(item["product"]),
            qty=format_quantity(item["quantity"]),
            unit=item["unit"],
        )
        for item in items
    )


async def show_incoming_orders(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    shop = await get_active_shop(update, context)
    if shop is None:
        await update.effective_message.reply_text(text=messages.SHOP_ONLY)
        return

    db: Database = context.bot_data["db"]
    radius = shop["radius_km"]
    # 1) SQL'da "kvadrat" bo'yicha tez filtr, 2) aniq masofa faqat qolganlari uchun
    candidates = await db.get_pending_orders_in_box(
        *bounding_box(shop["latitude"], shop["longitude"], radius)
    )
    nearby = nearest_within(
        shop["latitude"], shop["longitude"], candidates, radius, limit=MAX_INCOMING_SHOWN
    )

    if not nearby:
        await update.effective_message.reply_text(
            text=messages.INCOMING_EMPTY.format(radius=f"{radius:g}")
        )
        return

    await update.effective_message.reply_text(
        text=messages.INCOMING_TITLE.format(radius=f"{radius:g}", count=len(nearby))
    )
    for order, distance in nearby:
        items = await db.get_order_items(order["id"])
        text = messages.INCOMING_CARD.format(
            order_id=order["id"],
            distance=f"{distance:.1f}",
            customer=escape(order["customer_name"]),
            items=format_items(items),
            total=format_som(order["total_estimate"]),
        )
        await update.effective_message.reply_text(
            text=text, reply_markup=order_accept_keyboard(order["id"])
        )


async def accept_order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Buyurtma ostidagi "✅ Qabul qilaman" tugmasi bosilganda."""
    query = update.callback_query
    shop = await get_active_shop(update, context)
    if shop is None:
        await query.answer(text=messages.SHOP_ONLY, show_alert=True)
        return

    order_id = int(query.data.split(":")[1])
    db: Database = context.bot_data["db"]
    order = await db.get_order(order_id)

    if order is None or order["status"] != ORDER_PENDING:
        await query.answer(text=messages.ORDER_ALREADY_TAKEN, show_alert=True)
        await query.edit_message_reply_markup(reply_markup=None)
        return

    # tugma soxtalashtirilgan bo'lsa ham, uzoqdagi buyurtmani qabul qilib bo'lmaydi
    distance = haversine(shop["latitude"], shop["longitude"], order["latitude"], order["longitude"])
    if distance > shop["radius_km"]:
        await query.answer(text=messages.ORDER_OUT_OF_RANGE, show_alert=True)
        return

    if not await db.accept_order(order_id, shop["user_id"]):
        # shu orada boshqa do'konchi ulgurdi
        await query.answer(text=messages.ORDER_ALREADY_TAKEN, show_alert=True)
        await query.edit_message_reply_markup(reply_markup=None)
        return

    await query.answer()
    await query.edit_message_text(
        text=query.message.text_html
        + messages.ACCEPTED_BY_YOU.format(phone=escape(order["customer_phone"] or "—"))
    )
    logger.info("Buyurtma #%s qabul qilindi (do'konchi %s)", order_id, shop["user_id"])

    try:
        await context.bot.send_message(
            chat_id=order["customer_id"],
            text=messages.CUSTOMER_ORDER_ACCEPTED.format(
                order_id=order_id, shop_name=escape(shop["shop_name"])
            ),
        )
    except TelegramError:
        logger.warning("Xaridorga xabar yuborilmadi: %s", order["customer_id"])


async def show_shopping_list(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    shop = await get_active_shop(update, context)
    if shop is None:
        await update.effective_message.reply_text(text=messages.SHOP_ONLY)
        return

    db: Database = context.bot_data["db"]
    rows = await db.get_shop_accepted_items(shop["user_id"])
    if not rows:
        await update.effective_message.reply_text(text=messages.SHOPPING_LIST_EMPTY)
        return

    lines, budget = build_shopping_list([dict(row) for row in rows])
    order_count = len({row["order_id"] for row in rows})

    text = messages.SHOPPING_LIST_TITLE.format(orders=order_count)
    for n, line in enumerate(lines, start=1):
        buyers = ", ".join(
            f"{escape(name)}: {format_quantity(qty)} {line.unit}" for name, qty in line.buyers
        )
        text += messages.SHOPPING_LIST_LINE.format(
            n=n,
            product=escape(line.product),
            qty=format_quantity(line.quantity),
            unit=line.unit,
            total=format_som(line.total),
            buyers=buyers,
        )
    text += messages.SHOPPING_LIST_TOTAL.format(total=format_som(budget))

    for part in split_message(text):
        await update.effective_message.reply_text(text=part)