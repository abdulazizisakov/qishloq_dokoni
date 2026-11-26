"""Botni ishga tushirish nuqtasi."""

import logging

from telegram import BotCommand, Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    Defaults,
    MessageHandler,
    filters,
)

from bot.callbacks.admin import stats
from bot.callbacks.common import coming_soon, help_command, start, unknown_message
from bot.database.db import Database
from bot.keyboards import BTN_HELP, BTN_REGISTER
from bot.settings import settings
from bot.utils.logger import setup_logging

logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Har qanday kutilmagan xatoni logga yozadi, bot esa ishlashda davom etadi."""
    logger.exception("Kutilmagan xato", exc_info=context.error)


async def post_init(application: Application) -> None:
    """Bot ishga tushganda: bazaga ulanadi va Telegram menyusiga buyruqlarni qo'yadi."""
    db = Database(settings.db_path)
    await db.connect()
    application.bot_data["db"] = db

    await application.bot.set_my_commands(
        [
            BotCommand(command="start", description="Botni boshlash"),
            BotCommand(command="help", description="Yordam"),
        ]
    )


async def post_shutdown(application: Application) -> None:
    """Bot to'xtaganda bazani to'g'ri yopadi."""
    db: Database | None = application.bot_data.get("db")
    if db is not None:
        await db.close()


def main() -> None:
    setup_logging(settings.log_level)

    application = (
        Application.builder()
        .token(settings.bot_token)
        .defaults(Defaults(parse_mode=ParseMode.HTML))
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    # command handlers
    application.add_handler(CommandHandler(command="start", callback=start))
    application.add_handler(CommandHandler(command="help", callback=help_command))
    application.add_handler(CommandHandler(command="stats", callback=stats))

    # message handlers
    application.add_handler(MessageHandler(filters=filters.Text([BTN_HELP]), callback=help_command))
    application.add_handler(
        MessageHandler(filters=filters.Text([BTN_REGISTER]), callback=coming_soon)
    )

    # boshqa har qanday xabar (oxirida turishi shart)
    application.add_handler(MessageHandler(filters=filters.ALL, callback=unknown_message))

    # error handler
    application.add_error_handler(error_handler)

    logger.info("Bot ishga tushdi")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()