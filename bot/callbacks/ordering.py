"""Aholi buyurtma beradi: mahsulot → miqdor → birlik → narx → savat → manzil → tasdiqlash.

Savat context.user_data["cart"] da turadi va faqat oxirgi tasdiqlashda bazaga yoziladi.
"""

import logging
from html import escape

from telegram import Update
from telegram.ext import (
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from bot import messages
from bot.callbacks.common import start
from bot.constants import (
    MAX_ACTIVE_ORDERS,
    MAX_CART_ITEMS,
    PRODUCT_NAME_MAX,
    PRODUCT_NAME_MIN,
    ROLE_CUSTOMER,
    UNITS,
)
from bot.database.db import Database
from bot.keyboards import (
    BTN_ADD_MORE,
    BTN_CANCEL,
    BTN_CONFIRM_ORDER,
    BTN_FINISH_CART,
    BTN_HOME_ADDRESS,
    BTN_NEW_ORDER,
    address_keyboard,
    cancel_keyboard,
    cart_keyboard,
    confirm_keyboard,
    customer_menu,
    product_keyboard,
    unit_keyboard,
)
from bot.services.normalize import normalize_product
from bot.services.pricing import format_quantity, format_som, parse_price, parse_quantity

logger = logging.getLogger(__name__)

# suhbat bosqichlari
PRODUCT, QUANTITY, UNIT, PRICE, CART, ADDRESS, CONFIRM = range(10, 17)


def format_cart(cart: list[dict]) -> str:
    """Savatni chiroyli matn ko'rinishiga keltiradi."""
    text = messages.CART_TITLE
    total = 0
    for n, item in enumerate(cart, start=1):
        line_total = round(item["quantity"] * item["price"])
        total += line_total
        text += messages.CART_LINE.format(
            n=n,
            product=escape(item["product"]),
            qty=format_quantity(item["quantity"]),
            unit=item["unit"],
            price=format_som(item["price"]),
            total=format_som(line_total),
        )
    return text + messages.CART_TOTAL.format(total=format_som(total))


async def start_order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db: Database = context.bot_data["db"]
    user = await db.get_user(update.effective_user.id)

    if user is None:
        await update.effective_message.reply_text(text=messages.NOT_REGISTERED)
        return ConversationHandler.END
    if user["role"] != ROLE_CUSTOMER:
        await update.effective_message.reply_text(text=messages.UNKNOWN)
        return ConversationHandler.END

    active = await db.count_active_orders(user["user_id"])
    if active >= MAX_ACTIVE_ORDERS:
        await update.effective_message.reply_text(
            text=messages.TOO_MANY_ACTIVE_ORDERS.format(count=active)
        )
        return ConversationHandler.END

    context.user_data["cart"] = []
    await update.effective_message.reply_text(
        text=messages.ASK_PRODUCT, reply_markup=product_keyboard
    )
    return PRODUCT


async def receive_product(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    product = " ".join(update.effective_message.text.split())
    if not PRODUCT_NAME_MIN <= len(product) <= PRODUCT_NAME_MAX:
        await update.effective_message.reply_text(
            text=messages.PRODUCT_NAME_INVALID.format(min=PRODUCT_NAME_MIN, max=PRODUCT_NAME_MAX)
        )
        return PRODUCT

    context.user_data["item"] = {"product": product, "product_norm": normalize_product(product)}
    await update.effective_message.reply_text(
        text=messages.ASK_QUANTITY.format(product=escape(product)), reply_markup=cancel_keyboard
    )
    return QUANTITY


async def receive_quantity(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    quantity = parse_quantity(update.effective_message.text)
    if quantity is None:
        await update.effective_message.reply_text(text=messages.QUANTITY_INVALID)
        return QUANTITY

    context.user_data["item"]["quantity"] = quantity
    await update.effective_message.reply_text(text=messages.ASK_UNIT, reply_markup=unit_keyboard)
    return UNIT


async def receive_unit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    item = context.user_data["item"]
    item["unit"] = update.effective_message.text
    await update.effective_message.reply_text(
        text=messages.ASK_PRICE.format(unit=item["unit"], product=escape(item["product"])),
        reply_markup=cancel_keyboard,
    )
    return PRICE


async def unit_use_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.effective_message.reply_text(text=messages.UNIT_USE_BUTTON)
    return UNIT


async def receive_price(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    price = parse_price(update.effective_message.text)
    if price is None:
        await update.effective_message.reply_text(text=messages.PRICE_INVALID)
        return PRICE

    item = context.user_data.pop("item")
    item["price"] = price
    cart: list[dict] = context.user_data["cart"]
    cart.append(item)

    await update.effective_message.reply_text(
        text=format_cart(cart) + messages.CART_NEXT, reply_markup=cart_keyboard
    )
    return CART


async def add_more(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if len(context.user_data["cart"]) >= MAX_CART_ITEMS:
        await update.effective_message.reply_text(
            text=messages.CART_FULL.format(max=MAX_CART_ITEMS)
        )
        return CART

    await update.effective_message.reply_text(
        text=messages.ASK_PRODUCT, reply_markup=product_keyboard
    )
    return PRODUCT


async def finish_cart(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.effective_message.reply_text(
        text=messages.ASK_ADDRESS, reply_markup=address_keyboard
    )
    return ADDRESS


async def cart_use_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.effective_message.reply_text(text=messages.CART_USE_BUTTON)
    return CART


async def use_home_address(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db: Database = context.bot_data["db"]
    user = await db.get_user(update.effective_user.id)
    context.user_data["location"] = (user["latitude"], user["longitude"])
    return await ask_confirm(update, context)


async def use_current_location(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    location = update.effective_message.location
    context.user_data["location"] = (location.latitude, location.longitude)
    return await ask_confirm(update, context)


async def address_use_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.effective_message.reply_text(text=messages.ADDRESS_USE_BUTTON)
    return ADDRESS


async def ask_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = format_cart(context.user_data["cart"]) + "\n\n" + messages.CONFIRM_ORDER
    await update.effective_message.reply_text(text=text, reply_markup=confirm_keyboard)
    return CONFIRM


async def confirm_order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db: Database = context.bot_data["db"]
    latitude, longitude = context.user_data["location"]
    order_id = await db.create_order(
        customer_id=update.effective_user.id,
        latitude=latitude,
        longitude=longitude,
        items=context.user_data["cart"],
    )
    logger.info("Yangi buyurtma #%s (xaridor %s)", order_id, update.effective_user.id)

    context.user_data.clear()
    await update.effective_message.reply_text(
        text=messages.ORDER_CREATED.format(order_id=order_id), reply_markup=customer_menu
    )
    return ConversationHandler.END


async def confirm_use_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.effective_message.reply_text(text=messages.CONFIRM_USE_BUTTON)
    return CONFIRM


async def text_only(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Matn kutilayotganda rasm, ovoz va h.k. kelsa."""
    await update.effective_message.reply_text(text=messages.TEXT_ONLY)


async def cancel_order_draft(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.effective_message.reply_text(
        text=messages.ORDER_CANCELLED_DRAFT, reply_markup=customer_menu
    )
    return ConversationHandler.END


async def restart(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Suhbat o'rtasida /start bosilsa: savatni tozalab, bosh menyuga qaytaradi."""
    context.user_data.clear()
    await start(update, context)
    return ConversationHandler.END


def build_ordering_handler() -> ConversationHandler:
    text_input = filters.TEXT & ~filters.COMMAND & ~filters.Text([BTN_CANCEL])
    not_text = ~filters.TEXT & ~filters.COMMAND

    return ConversationHandler(
        entry_points=[MessageHandler(filters=filters.Text([BTN_NEW_ORDER]), callback=start_order)],
        states={
            PRODUCT: [
                MessageHandler(filters=text_input, callback=receive_product),
                MessageHandler(filters=not_text, callback=text_only),
            ],
            QUANTITY: [
                MessageHandler(filters=text_input, callback=receive_quantity),
                MessageHandler(filters=not_text, callback=text_only),
            ],
            UNIT: [
                MessageHandler(filters=filters.Text(list(UNITS)), callback=receive_unit),
                MessageHandler(
                    filters=~filters.COMMAND & ~filters.Text([BTN_CANCEL]), callback=unit_use_button
                ),
            ],
            PRICE: [
                MessageHandler(filters=text_input, callback=receive_price),
                MessageHandler(filters=not_text, callback=text_only),
            ],
            CART: [
                MessageHandler(filters=filters.Text([BTN_ADD_MORE]), callback=add_more),
                MessageHandler(filters=filters.Text([BTN_FINISH_CART]), callback=finish_cart),
                MessageHandler(
                    filters=~filters.COMMAND & ~filters.Text([BTN_CANCEL]), callback=cart_use_button
                ),
            ],
            ADDRESS: [
                MessageHandler(filters=filters.Text([BTN_HOME_ADDRESS]), callback=use_home_address),
                MessageHandler(filters=filters.LOCATION, callback=use_current_location),
                MessageHandler(
                    filters=~filters.COMMAND & ~filters.Text([BTN_CANCEL]),
                    callback=address_use_button,
                ),
            ],
            CONFIRM: [
                MessageHandler(filters=filters.Text([BTN_CONFIRM_ORDER]), callback=confirm_order),
                MessageHandler(
                    filters=~filters.COMMAND & ~filters.Text([BTN_CANCEL]),
                    callback=confirm_use_button,
                ),
            ],
        },
        fallbacks=[
            MessageHandler(filters=filters.Text([BTN_CANCEL]), callback=cancel_order_draft),
            CommandHandler(command="cancel", callback=cancel_order_draft),
            CommandHandler(command="start", callback=restart),
        ],
        name="ordering",
    )