"""Botni ishga tushirish nuqtasi."""

import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from bot.settings import settings
from bot.utils.logger import setup_logging

logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Vaqtinchalik: sozlamalar to'g'ri ishlayotganini tekshirish uchun."""
    await update.effective_message.reply_text(
        f"Assalomu alaykum, {update.effective_user.first_name}! Sozlamalar ishlayapti ✅"
    )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Har qanday kutilmagan xatoni logga yozadi, bot esa ishlashda davom etadi."""
    logger.exception("Kutilmagan xato", exc_info=context.error)


def main() -> None:
    setup_logging(settings.log_level)

    application = Application.builder().token(settings.bot_token).build()

    # command handlers
    application.add_handler(CommandHandler(command="start", callback=start))

    # error handler
    application.add_error_handler(error_handler)

    logger.info("Bot ishga tushdi")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()