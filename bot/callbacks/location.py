"""Ikkala rol uchun: "📍 Manzilni yangilash" (uy yoki do'kon joylashuvi)."""

import logging

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes, ConversationHandler, MessageHandler, filters

from bot import messages
from bot.callbacks.common import start
from bot.callbacks.menus import show_main_menu
from bot.constants import ROLE_CUSTOMER
from bot.database.db import Database
from bot.keyboards import BTN_CANCEL, BTN_UPDATE_LOCATION, location_keyboard
from bot.utils.telegram import safe_reply

logger = logging.getLogger(__name__)

# suhbat bosqichi
NEW_LOCATION = 30


async def ask_new_location(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db: Database = context.bot_data["db"]
    user = await db.get_user(update.effective_user.id)
    if user is None:
        await safe_reply(update, text=messages.NOT_REGISTERED)
        return ConversationHandler.END

    place = messages.PLACE_HOME if user["role"] == ROLE_CUSTOMER else messages.PLACE_SHOP
    await safe_reply(
        update,
        text=messages.ASK_NEW_LOCATION.format(place=place.lower()),
        reply_markup=location_keyboard,
    )
    return NEW_LOCATION


async def receive_new_location(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db: Database = context.bot_data["db"]
    location = update.effective_message.location
    user_id = update.effective_user.id
    await db.update_location(user_id, location.latitude, location.longitude)
    logger.info("Manzil yangilandi: %s", user_id)

    user = await db.get_user(user_id)
    if user["role"] == ROLE_CUSTOMER:
        text = messages.LOCATION_UPDATED_CUSTOMER
    else:
        text = messages.LOCATION_UPDATED_SHOP.format(radius=f"{user['radius_km']:g}")
    await show_main_menu(update.effective_message, user, text)
    return ConversationHandler.END


async def use_location_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await safe_reply(update, text=messages.NEW_LOCATION_USE_BUTTON)
    return NEW_LOCATION


async def cancel_location(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db: Database = context.bot_data["db"]
    user = await db.get_user(update.effective_user.id)
    await show_main_menu(update.effective_message, user, messages.CANCELLED)
    return ConversationHandler.END


async def restart(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await start(update, context)
    return ConversationHandler.END


def build_location_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters=filters.Text([BTN_UPDATE_LOCATION]), callback=ask_new_location)
        ],
        states={
            NEW_LOCATION: [
                MessageHandler(filters=filters.LOCATION, callback=receive_new_location),
                MessageHandler(filters=filters.Text([BTN_CANCEL]), callback=cancel_location),
                CommandHandler(command="cancel", callback=cancel_location),
                CommandHandler(command="start", callback=restart),
                MessageHandler(filters=filters.ALL, callback=use_location_button),
            ],
        },
        fallbacks=[CommandHandler(command="cancel", callback=cancel_location)],
        name="location",
        persistent=True,
    )