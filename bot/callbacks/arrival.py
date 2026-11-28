"""Do'konchi bozordan qaytdi: har bir mahsulotning haqiqiy narxini kiritadi.

Oxirida yakuniy hisob ko'rsatiladi va "📦 Do'konga keldi" bosilganda xaridorga xabar boradi.
"""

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
from bot.callbacks.shop import get_active_shop, notify
from bot.database.db import Database
from bot.keyboards import (
    BTN_CANCEL,
    BTN_CONFIRM_ARRIVAL,
    BTN_NOT_FOUND,
    BTN_PRICE_AS_ESTIMATED,
    CB_ARRIVED,
    actual_price_keyboard,
    confirm_arrival_keyboard,
    shop_menu,
)
from bot.services.billing import amount_to_pay, compute_totals, refund_amount
from bot.services.pricing import format_quantity, format_som, parse_price
from bot.utils.telegram import safe_reply

logger = logging.getLogger(__name__)

# suhbat bosqichlari
ACTUAL_PRICE, CONFIRM_ARRIVAL = range(20, 22)


async def start_arrival(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Buyurtma kartasidagi "🧾 Bozordan keldim" tugmasi."""
    query = update.callback_query
    shop = await get_active_shop(update, context)
    order_id = int(query.data.split(":")[1])
    db: Database = context.bot_data["db"]
    order = await db.get_order(order_id)

    if shop is None or order is None or order["shop_id"] != shop["user_id"]:
        await query.answer(text=messages.ACTION_NOT_AVAILABLE, show_alert=True)
        return ConversationHandler.END
    if order["status"] != "accepted":
        await query.answer(text=messages.ACTION_NOT_AVAILABLE, show_alert=True)
        return ConversationHandler.END

    await query.answer()
    items = await db.get_order_items(order_id)
    context.user_data["arrival"] = {
        "order_id": order_id,
        "items": [dict(item) for item in items],
        "index": 0,
        "prices": {},  # mahsulot_id -> haqiqiy narx yoki None
    }
    return await ask_next_price(update, context)


async def ask_next_price(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    arrival = context.user_data["arrival"]
    items = arrival["items"]
    if arrival["index"] >= len(items):
        return await show_summary(update, context)

    item = items[arrival["index"]]
    await safe_reply(
        update,
        text=messages.ARRIVAL_ASK_PRICE.format(
            order_id=arrival["order_id"],
            n=arrival["index"] + 1,
            count=len(items),
            product=escape(item["product"]),
            qty=format_quantity(item["quantity"]),
            unit=item["unit"],
            estimate=format_som(item["price_estimate"]),
        ),
        reply_markup=actual_price_keyboard,
    )
    return ACTUAL_PRICE


async def save_price(update: Update, context: ContextTypes.DEFAULT_TYPE, price: int | None) -> int:
    arrival = context.user_data["arrival"]
    item = arrival["items"][arrival["index"]]
    arrival["prices"][item["id"]] = price
    arrival["index"] += 1
    return await ask_next_price(update, context)


async def receive_actual_price(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    price = parse_price(update.effective_message.text)
    if price is None:
        await safe_reply(update, text=messages.PRICE_INVALID)
        return ACTUAL_PRICE
    return await save_price(update, context, price)


async def price_as_estimated(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    arrival = context.user_data["arrival"]
    item = arrival["items"][arrival["index"]]
    return await save_price(update, context, item["price_estimate"])


async def item_not_found(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    return await save_price(update, context, None)


def calculate(order, arrival: dict) -> dict:
    """Kiritilgan narxlar bo'yicha yakuniy hisob."""
    markup = order["markup_percent"] or 0
    items = [
        {"quantity": item["quantity"], "price_actual": arrival["prices"][item["id"]]}
        for item in arrival["items"]
    ]
    total_actual, total_final = compute_totals(items, markup)
    return {
        "markup": markup,
        "total_actual": total_actual,
        "total_final": total_final,
        "to_pay": amount_to_pay(total_final, order["deposit_amount"], bool(order["deposit_paid"])),
        "refund": refund_amount(total_final, order["deposit_amount"], bool(order["deposit_paid"])),
    }


def refund_line(totals: dict) -> str:
    if totals["refund"]:
        return messages.REFUND_LINE.format(amount=format_som(totals["refund"]))
    return ""


def summary_lines(arrival: dict) -> str:
    lines = []
    for item in arrival["items"]:
        price = arrival["prices"][item["id"]]
        if price is None:
            lines.append(messages.ARRIVAL_SUMMARY_NOT_FOUND.format(product=escape(item["product"])))
        else:
            lines.append(
                messages.ARRIVAL_SUMMARY_LINE.format(
                    product=escape(item["product"]),
                    qty=format_quantity(item["quantity"]),
                    unit=item["unit"],
                    price=format_som(price),
                    total=format_som(round(item["quantity"] * price)),
                )
            )
    return "\n".join(lines)


def deposit_line(order) -> str:
    if order["deposit_amount"] and order["deposit_paid"]:
        return messages.ARRIVAL_DEPOSIT_LINE.format(amount=format_som(order["deposit_amount"]))
    return ""


async def show_summary(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db: Database = context.bot_data["db"]
    arrival = context.user_data["arrival"]
    order = await db.get_order(arrival["order_id"])
    totals = calculate(order, arrival)

    await safe_reply(
        update,
        text=messages.ARRIVAL_SUMMARY.format(
            order_id=order["id"],
            lines=summary_lines(arrival),
            actual=format_som(totals["total_actual"]),
            markup=f"{totals['markup']:g}",
            markup_amount=format_som(totals["total_final"] - totals["total_actual"]),
            final=format_som(totals["total_final"]),
            deposit=deposit_line(order),
            to_pay=format_som(totals["to_pay"]),
            refund=refund_line(totals),
        ),
        reply_markup=confirm_arrival_keyboard,
    )
    return CONFIRM_ARRIVAL


async def confirm_arrival(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db: Database = context.bot_data["db"]
    shop = await get_active_shop(update, context)
    arrival = context.user_data.pop("arrival")
    order = await db.get_order(arrival["order_id"])
    totals = calculate(order, arrival)

    new_status = await db.mark_order_arrived(
        order_id=order["id"],
        shop_id=update.effective_user.id,
        actual_prices=arrival["prices"],
        total_actual=totals["total_actual"],
        total_final=totals["total_final"],
    )
    if new_status is None:
        await safe_reply(update, text=messages.ACTION_NOT_AVAILABLE, reply_markup=shop_menu)
        return ConversationHandler.END

    logger.info("Buyurtma #%s: %s", order["id"], new_status)
    shop_phone = escape(shop["phone"] or "—") if shop else "—"

    if new_status == "ready":
        await safe_reply(
            update,
            text=messages.ARRIVAL_DONE_SHOP.format(order_id=order["id"]),
            reply_markup=shop_menu,
        )
        await notify(
            context,
            order["customer_id"],
            messages.CUSTOMER_ORDER_READY.format(
                order_id=order["id"],
                lines=summary_lines(arrival),
                final=format_som(totals["total_final"]),
                deposit=deposit_line(order),
                to_pay=format_som(totals["to_pay"]),
                refund=refund_line(totals),
                shop_name=escape(shop["shop_name"]) if shop else "",
                shop_phone=shop_phone,
            ),
        )
    else:
        await safe_reply(
            update,
            text=messages.ARRIVAL_NOTHING_FOUND_SHOP.format(order_id=order["id"]),
            reply_markup=shop_menu,
        )
        await notify(
            context,
            order["customer_id"],
            messages.CUSTOMER_NOTHING_FOUND.format(order_id=order["id"], shop_phone=shop_phone),
        )
    return ConversationHandler.END


async def use_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await safe_reply(update, text=messages.CART_USE_BUTTON)
    return CONFIRM_ARRIVAL


async def cancel_arrival(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.pop("arrival", None)
    await safe_reply(update, text=messages.ARRIVAL_CANCELLED, reply_markup=shop_menu)
    return ConversationHandler.END


async def restart(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.pop("arrival", None)
    await start(update, context)
    return ConversationHandler.END


def build_arrival_handler() -> ConversationHandler:
    text_input = filters.TEXT & ~filters.COMMAND & ~filters.Text([BTN_CANCEL])

    # Suhbat inline tugmadan boshlanadi. Kutubxona bunday holatda "per_message" haqida
    # ogohlantirish beradi; bizning holatda bu kutilgan va xavfsiz, shuning uchun o'chiramiz.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=".*per_message.*", category=PTBUserWarning)
        return ConversationHandler(
            entry_points=[CallbackQueryHandler(callback=start_arrival, pattern=rf"^{CB_ARRIVED}:")],
            states={
                ACTUAL_PRICE: [
                    MessageHandler(
                        filters=filters.Text([BTN_PRICE_AS_ESTIMATED]), callback=price_as_estimated
                    ),
                    MessageHandler(filters=filters.Text([BTN_NOT_FOUND]), callback=item_not_found),
                    MessageHandler(filters=text_input, callback=receive_actual_price),
                ],
                CONFIRM_ARRIVAL: [
                    MessageHandler(
                        filters=filters.Text([BTN_CONFIRM_ARRIVAL]), callback=confirm_arrival
                    ),
                    MessageHandler(filters=text_input, callback=use_buttons),
                ],
            },
            fallbacks=[
                MessageHandler(filters=filters.Text([BTN_CANCEL]), callback=cancel_arrival),
                CommandHandler(command="cancel", callback=cancel_arrival),
                CommandHandler(command="start", callback=restart),
            ],
            name="arrival",
            persistent=True,
        )