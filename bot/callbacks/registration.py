"""Ro'yxatdan o'tish: telefon → rol → (do'kon nomi) → joylashuv.

Bu ko'p bosqichli suhbat ConversationHandler orqali boshqariladi. Har bir funksiya
keyingi bosqich raqamini qaytaradi, bot esa foydalanuvchi qayerda turganini eslab qoladi.
Suhbat davomida yig'ilgan ma'lumotlar context.user_data da vaqtincha saqlanadi.
"""

import logging
from html import escape

from telegram import ReplyKeyboardRemove, Update
from telegram.error import TelegramError
from telegram.ext import (
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from bot import messages
from bot.callbacks.menus import show_main_menu
from bot.constants import ROLE_CUSTOMER, ROLE_SHOP_OWNER, SHOP_NAME_MAX, SHOP_NAME_MIN
from bot.database.db import Database
from bot.keyboards import (
    BTN_CANCEL,
    BTN_REGISTER,
    BTN_ROLE_CUSTOMER,
    BTN_ROLE_SHOP,
    cancel_keyboard,
    customer_menu,
    location_keyboard,
    phone_keyboard,
    role_keyboard,
    shop_decision_keyboard,
    start_keyboard,
)
from bot.settings import settings

logger = logging.getLogger(__name__)

# suhbat bosqichlari
PHONE, ROLE, SHOP_NAME, LOCATION = range(4)


async def ask_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db: Database = context.bot_data["db"]
    user = await db.get_user(update.effective_user.id)
    if user is not None:
        await show_main_menu(update.effective_message, user, messages.ALREADY_REGISTERED)
        return ConversationHandler.END

    context.user_data.clear()
    await update.effective_message.reply_text(text=messages.ASK_PHONE, reply_markup=phone_keyboard)
    return PHONE


async def receive_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    contact = update.effective_message.contact
    # Telegram boshqa odamning kontaktini ham yuborishga ruxsat beradi, shuni tekshiramiz
    if contact.user_id != update.effective_user.id:
        await update.effective_message.reply_text(text=messages.PHONE_NOT_YOURS)
        return PHONE

    context.user_data["phone"] = contact.phone_number
    await update.effective_message.reply_text(text=messages.ASK_ROLE, reply_markup=role_keyboard)
    return ROLE


async def phone_use_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.effective_message.reply_text(text=messages.PHONE_USE_BUTTON)
    return PHONE


async def choose_customer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["role"] = ROLE_CUSTOMER
    await update.effective_message.reply_text(
        text=messages.ASK_LOCATION.format(place=messages.PLACE_HOME),
        reply_markup=location_keyboard,
    )
    return LOCATION


async def choose_shop_owner(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["role"] = ROLE_SHOP_OWNER
    await update.effective_message.reply_text(
        text=messages.ASK_SHOP_NAME, reply_markup=cancel_keyboard
    )
    return SHOP_NAME


async def role_use_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.effective_message.reply_text(text=messages.ROLE_USE_BUTTON)
    return ROLE


async def receive_shop_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    shop_name = " ".join(update.effective_message.text.split())  # ortiqcha bo'shliqlarsiz
    if not SHOP_NAME_MIN <= len(shop_name) <= SHOP_NAME_MAX:
        await update.effective_message.reply_text(
            text=messages.SHOP_NAME_INVALID.format(min=SHOP_NAME_MIN, max=SHOP_NAME_MAX)
        )
        return SHOP_NAME

    context.user_data["shop_name"] = shop_name
    await update.effective_message.reply_text(
        text=messages.ASK_LOCATION.format(place=messages.PLACE_SHOP),
        reply_markup=location_keyboard,
    )
    return LOCATION


async def receive_location(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db: Database = context.bot_data["db"]
    tg_user = update.effective_user
    location = update.effective_message.location
    data = context.user_data

    await db.add_user(
        user_id=tg_user.id,
        full_name=tg_user.full_name,
        phone=data["phone"],
        role=data["role"],
        latitude=location.latitude,
        longitude=location.longitude,
        shop_name=data.get("shop_name"),
    )
    logger.info("Yangi foydalanuvchi: %s (%s)", tg_user.id, data["role"])

    if data["role"] == ROLE_CUSTOMER:
        await update.effective_message.reply_text(
            text=messages.REGISTERED_CUSTOMER, reply_markup=customer_menu
        )
    else:
        await update.effective_message.reply_text(
            text=messages.REGISTERED_SHOP, reply_markup=ReplyKeyboardRemove()
        )
        await notify_admins_about_shop(context, tg_user.id, tg_user.full_name, data)

    data.clear()
    return ConversationHandler.END


async def location_use_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.effective_message.reply_text(text=messages.LOCATION_USE_BUTTON)
    return LOCATION


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.effective_message.reply_text(text=messages.CANCELLED, reply_markup=start_keyboard)
    return ConversationHandler.END


async def notify_admins_about_shop(
    context: ContextTypes.DEFAULT_TYPE, user_id: int, full_name: str, data: dict
) -> None:
    """Yangi do'konchi haqida barcha adminlarga tasdiqlash tugmalari bilan xabar yuboradi."""
    text = messages.ADMIN_NEW_SHOP.format(
        shop_name=escape(data["shop_name"]),
        full_name=escape(full_name),
        phone=escape(data["phone"]),
        user_id=user_id,
    )
    for admin_id in settings.admin_ids:
        try:
            await context.bot.send_message(
                chat_id=admin_id, text=text, reply_markup=shop_decision_keyboard(user_id)
            )
        except TelegramError:
            # admin botga hali /start bosmagan bo'lsa, xabar yetib bormaydi
            logger.warning("Adminga xabar yuborilmadi: %s", admin_id)


def build_registration_handler() -> ConversationHandler:
    cancel_handlers = [
        CommandHandler(command="cancel", callback=cancel),
        MessageHandler(filters=filters.Text([BTN_CANCEL]), callback=cancel),
    ]

    return ConversationHandler(
        entry_points=[MessageHandler(filters=filters.Text([BTN_REGISTER]), callback=ask_phone)],
        states={
            PHONE: [
                MessageHandler(filters=filters.CONTACT, callback=receive_phone),
                *cancel_handlers,
                MessageHandler(filters=filters.ALL, callback=phone_use_button),
            ],
            ROLE: [
                MessageHandler(filters=filters.Text([BTN_ROLE_CUSTOMER]), callback=choose_customer),
                MessageHandler(filters=filters.Text([BTN_ROLE_SHOP]), callback=choose_shop_owner),
                *cancel_handlers,
                MessageHandler(filters=filters.ALL, callback=role_use_button),
            ],
            SHOP_NAME: [
                *cancel_handlers,
                MessageHandler(filters=filters.TEXT & ~filters.COMMAND, callback=receive_shop_name),
            ],
            LOCATION: [
                MessageHandler(filters=filters.LOCATION, callback=receive_location),
                *cancel_handlers,
                MessageHandler(filters=filters.ALL, callback=location_use_button),
            ],
        },
        fallbacks=cancel_handlers,
        name="registration",
        persistent=True,
    )