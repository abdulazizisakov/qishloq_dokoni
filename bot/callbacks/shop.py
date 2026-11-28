"""Do'konchi uchun: yangi buyurtmalar, qabul qilish, avans, bozor ro'yxati, yakunlash."""

import logging
from html import escape

import aiosqlite
from telegram import Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from bot import messages
from bot.constants import ORDER_PENDING, ORDER_STATUS_LABELS, ROLE_SHOP_OWNER, SHOP_APPROVED
from bot.database.db import Database
from bot.keyboards import DEPOSIT_OPTIONS, order_accept_keyboard, shop_order_keyboard
from bot.services.billing import apply_markup, deposit_for
from bot.services.card import format_card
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


async def notify(context: ContextTypes.DEFAULT_TYPE, chat_id: int, text: str) -> None:
    """Boshqa foydalanuvchiga xabar yuboradi; yetib bormasa, faqat logga yozadi."""
    try:
        await context.bot.send_message(chat_id=chat_id, text=text)
    except TelegramError:
        logger.warning("Xabar yuborilmadi: %s", chat_id)


def format_items(items: list[aiosqlite.Row]) -> str:
    return "\n".join(
        messages.ORDER_ITEM_LINE.format(
            product=escape(item["product"]),
            qty=format_quantity(item["quantity"]),
            unit=item["unit"],
        )
        for item in items
    )


def card_line(shop) -> str:
    """Avans so'ralganda xaridorga ko'rsatiladigan karta (do'konchi kiritgan bo'lsa)."""
    if not shop["card_number"]:
        return ""
    return messages.DEPOSIT_CARD_LINE.format(
        number=format_card(shop["card_number"]), holder=escape(shop["card_holder"] or "")
    )


def reliability_warning(no_show_count: int) -> str:
    return messages.UNRELIABLE_CUSTOMER.format(count=no_show_count) if no_show_count else ""


def format_shop_order(order, items: list[aiosqlite.Row]) -> str:
    """Do'konchi ko'radigan buyurtma kartasi."""
    if order["status"] == "ready":
        total_label, total = messages.TOTAL_FINAL_LABEL, order["total_final"]
    else:
        total_label = messages.TOTAL_ESTIMATE_LABEL
        total = apply_markup(order["total_estimate"], order["markup_percent"] or 0)

    deposit = ""
    if order["deposit_amount"]:
        template = messages.DEPOSIT_RECEIVED if order["deposit_paid"] else messages.DEPOSIT_WAITING
        deposit = template.format(amount=format_som(order["deposit_amount"]))

    return messages.SHOP_ORDER_CARD.format(
        order_id=order["id"],
        status=ORDER_STATUS_LABELS[order["status"]],
        customer=escape(order["customer_name"]),
        phone=escape(order["customer_phone"] or "—"),
        warning=reliability_warning(order["no_show_count"]),
        items=format_items(items),
        total_label=total_label,
        total=format_som(total),
        deposit=deposit,
    )


async def refresh_order_card(query, db: Database, order_id: int) -> None:
    """Buyurtma kartasini yangi holat va tugmalar bilan qayta chizadi."""
    order = await db.get_order(order_id)
    items = await db.get_order_items(order_id)
    await query.edit_message_text(
        text=format_shop_order(order, items), reply_markup=shop_order_keyboard(order)
    )


# ---------- yangi buyurtmalar ----------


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
            customer=escape(order["customer_name"]) + reliability_warning(order["no_show_count"]),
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
    logger.info("Buyurtma #%s qabul qilindi (do'konchi %s)", order_id, shop["user_id"])
    # endi karta "qabul qilingan buyurtma" ko'rinishida: telefon, avans va boshqa tugmalar bilan
    await refresh_order_card(query, db, order_id)

    await notify(
        context,
        order["customer_id"],
        messages.CUSTOMER_ORDER_ACCEPTED.format(
            order_id=order_id,
            shop_name=escape(shop["shop_name"]),
            markup=f"{shop['markup_percent']:g}",
            shop_phone=escape(shop["phone"] or "—"),
        ),
    )


# ---------- qabul qilingan buyurtmalar ----------


async def show_shop_orders(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    shop = await get_active_shop(update, context)
    if shop is None:
        await update.effective_message.reply_text(text=messages.SHOP_ONLY)
        return

    db: Database = context.bot_data["db"]
    orders = await db.get_shop_orders(shop["user_id"])
    if not orders:
        await update.effective_message.reply_text(text=messages.SHOP_ORDERS_EMPTY)
        return

    await update.effective_message.reply_text(
        text=messages.SHOP_ORDERS_TITLE.format(count=len(orders))
    )
    for order in orders:
        items = await db.get_order_items(order["id"])
        await update.effective_message.reply_text(
            text=format_shop_order(order, items), reply_markup=shop_order_keyboard(order)
        )


async def request_deposit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """ "💵 Avans 20%" / "50%" tugmasi."""
    query = update.callback_query
    shop = await get_active_shop(update, context)
    if shop is None:
        await query.answer(text=messages.SHOP_ONLY, show_alert=True)
        return

    _, order_id_str, percent_str = query.data.split(":")
    order_id, percent = int(order_id_str), int(percent_str)
    if percent not in DEPOSIT_OPTIONS:
        await query.answer()
        return

    db: Database = context.bot_data["db"]
    order = await db.get_order(order_id)
    if order is None or order["shop_id"] != shop["user_id"]:
        await query.answer(text=messages.ACTION_NOT_AVAILABLE, show_alert=True)
        return

    amount = deposit_for(order["total_estimate"], order["markup_percent"] or 0, percent)
    if not await db.request_deposit(order_id, shop["user_id"], amount):
        await query.answer(text=messages.ACTION_NOT_AVAILABLE, show_alert=True)
        return

    await query.answer(
        text=messages.DEPOSIT_REQUESTED_SHOP.format(order_id=order_id, amount=format_som(amount))
    )
    await refresh_order_card(query, db, order_id)
    await notify(
        context,
        order["customer_id"],
        messages.DEPOSIT_REQUESTED_CUSTOMER.format(
            shop_name=escape(shop["shop_name"]),
            order_id=order_id,
            amount=format_som(amount),
            shop_phone=escape(shop["phone"] or "—"),
        )
        + card_line(shop),
    )


async def deposit_paid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """ "✅ Avans olindi" tugmasi."""
    query = update.callback_query
    shop = await get_active_shop(update, context)
    if shop is None:
        await query.answer(text=messages.SHOP_ONLY, show_alert=True)
        return

    order_id = int(query.data.split(":")[1])
    db: Database = context.bot_data["db"]
    if not await db.mark_deposit_paid(order_id, shop["user_id"]):
        await query.answer(text=messages.ACTION_NOT_AVAILABLE, show_alert=True)
        return

    await query.answer(text=messages.DEPOSIT_PAID_SHOP.format(order_id=order_id))
    await refresh_order_card(query, db, order_id)
    order = await db.get_order(order_id)
    await notify(
        context, order["customer_id"], messages.DEPOSIT_PAID_CUSTOMER.format(order_id=order_id)
    )


async def complete_order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """ "✔️ Topshirildi" / "⚠️ Olib ketilmadi" tugmalari."""
    query = update.callback_query
    shop = await get_active_shop(update, context)
    if shop is None:
        await query.answer(text=messages.SHOP_ONLY, show_alert=True)
        return

    _, order_id_str, result = query.data.split(":")
    order_id = int(order_id_str)
    delivered = result == "delivered"

    db: Database = context.bot_data["db"]
    if not await db.complete_order(order_id, shop["user_id"], delivered=delivered):
        await query.answer(text=messages.ACTION_NOT_AVAILABLE, show_alert=True)
        await query.edit_message_reply_markup(reply_markup=None)
        return

    await query.answer()
    mark = messages.COMPLETED_DELIVERED if delivered else messages.COMPLETED_NOT_PICKED
    await query.edit_message_text(text=query.message.text_html + mark)
    logger.info("Buyurtma #%s yopildi: %s", order_id, result)

    order = await db.get_order(order_id)
    template = messages.CUSTOMER_ORDER_DELIVERED if delivered else messages.CUSTOMER_NOT_PICKED
    await notify(context, order["customer_id"], template.format(order_id=order_id))


# ---------- bozor ro'yxati ----------


async def show_shopping_list(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    shop = await get_active_shop(update, context)
    if shop is None:
        await update.effective_message.reply_text(text=messages.SHOP_ONLY)
        return

    db: Database = context.bot_data["db"]
    rows = await db.get_shop_accepted_items(shop["user_id"])
    awaiting = await db.count_awaiting_deposit(shop["user_id"])
    note = messages.AWAITING_DEPOSIT_NOTE.format(count=awaiting) if awaiting else ""

    if not rows:
        await update.effective_message.reply_text(text=messages.SHOPPING_LIST_EMPTY + note)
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
    text += messages.SHOPPING_LIST_TOTAL.format(total=format_som(budget)) + note

    for part in split_message(text):
        await update.effective_message.reply_text(text=part)