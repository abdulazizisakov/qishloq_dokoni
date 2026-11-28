"""Aholi uchun: "Mening buyurtmalarim" va buyurtmani bekor qilish."""

import logging
from html import escape

from telegram import Update
from telegram.ext import ContextTypes

from bot import messages
from bot.constants import ORDER_PENDING, ORDER_STATUS_LABELS, ROLE_CUSTOMER
from bot.database.db import Database
from bot.keyboards import order_cancel_keyboard
from bot.services.billing import amount_to_pay
from bot.services.pricing import format_quantity, format_som

logger = logging.getLogger(__name__)


async def show_my_orders(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db: Database = context.bot_data["db"]
    user = await db.get_user(update.effective_user.id)
    if user is None or user["role"] != ROLE_CUSTOMER:
        await update.effective_message.reply_text(text=messages.UNKNOWN)
        return

    orders = await db.get_customer_orders(user["user_id"], limit=5)
    if not orders:
        await update.effective_message.reply_text(text=messages.NO_ORDERS)
        return

    await update.effective_message.reply_text(text=messages.MY_ORDERS_TITLE)
    # har bir buyurtma alohida xabar: kutilayotganining ostida "Bekor qilish" tugmasi bo'ladi
    for order in reversed(orders):
        items = await db.get_order_items(order["id"])
        items_text = "\n".join(
            messages.ORDER_ITEM_LINE.format(
                product=escape(item["product"]),
                qty=format_quantity(item["quantity"]),
                unit=item["unit"],
            )
            for item in items
        )
        text = messages.ORDER_CARD.format(
            order_id=order["id"],
            date=order["created_at"][:10],
            status=ORDER_STATUS_LABELS[order["status"]],
            items=items_text,
            total=format_som(order["total_estimate"]),
        )
        if order["total_final"] is not None:
            to_pay = amount_to_pay(
                order["total_final"], order["deposit_amount"], bool(order["deposit_paid"])
            )
            text += messages.ORDER_FINAL_LINE.format(
                final=format_som(order["total_final"]), to_pay=format_som(to_pay)
            )
        keyboard = order_cancel_keyboard(order["id"]) if order["status"] == ORDER_PENDING else None
        await update.effective_message.reply_text(text=text, reply_markup=keyboard)


async def cancel_order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Buyurtma ostidagi "❌ Bekor qilish" tugmasi bosilganda."""
    query = update.callback_query
    order_id = int(query.data.split(":")[1])

    db: Database = context.bot_data["db"]
    # customer_id ham tekshiriladi: birovning buyurtmasini bekor qilib bo'lmaydi
    if not await db.cancel_order(order_id, update.effective_user.id):
        await query.answer(text=messages.ORDER_CANCEL_TOO_LATE, show_alert=True)
        await query.edit_message_reply_markup(reply_markup=None)
        return

    await query.answer()
    await query.edit_message_text(text=query.message.text_html + messages.ORDER_CANCEL_DONE)
    logger.info("Buyurtma #%s bekor qilindi (xaridor %s)", order_id, update.effective_user.id)