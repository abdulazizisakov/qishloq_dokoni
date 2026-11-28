"""Botni ishga tushirish nuqtasi."""

import asyncio
import contextlib
import logging

from telegram import BotCommand, Update
from telegram.constants import ParseMode
from telegram.error import NetworkError
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    Defaults,
    MessageHandler,
    PersistenceInput,
    PicklePersistence,
    filters,
)

from bot.callbacks.admin import shop_decision, stats
from bot.callbacks.announce import announce_decision, show_announce_preview
from bot.callbacks.arrival import build_arrival_handler
from bot.callbacks.common import help_command, start, unknown_message
from bot.callbacks.location import build_location_handler
from bot.callbacks.my_orders import cancel_order, show_my_orders
from bot.callbacks.ordering import build_ordering_handler
from bot.callbacks.registration import build_registration_handler
from bot.callbacks.shop import (
    accept_order,
    complete_order,
    deposit_paid,
    request_deposit,
    show_incoming_orders,
    show_shop_orders,
    show_shopping_list,
)
from bot.callbacks.shop_settings import (
    build_card_handler,
    change_setting,
    clear_card,
    show_shop_settings,
)
from bot.database.db import Database
from bot.keyboards import (
    BTN_GOING_TO_MARKET,
    BTN_HELP,
    BTN_INCOMING_ORDERS,
    BTN_MY_ORDERS,
    BTN_SHOP_ORDERS,
    BTN_SHOP_SETTINGS,
    BTN_SHOPPING_LIST,
    CB_ANNOUNCE,
    CB_CLEAR_CARD,
    CB_COMPLETE,
    CB_DEPOSIT_PAID,
    CB_DEPOSIT_REQUEST,
    CB_ORDER_ACCEPT,
    CB_ORDER_CANCEL,
    CB_SET_MARKUP,
    CB_SET_RADIUS,
    CB_SHOP_DECISION,
)
from bot.maintenance import run_maintenance
from bot.settings import settings
from bot.utils.logger import setup_logging

logger = logging.getLogger(__name__)

# suhbat holati va savat shu faylda saqlanadi: bot qayta ishga tushsa ham yo'qolmaydi
STATE_FILE = settings.db_path.parent / "state.pickle"
BACKUP_DIR = settings.db_path.parent / "backups"


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Har qanday kutilmagan xatoni logga yozadi, bot esa ishlashda davom etadi."""
    if isinstance(context.error, NetworkError):
        # internet uzilishi yoki sekinligi: kod xatosi emas, kutubxona o'zi qayta urinadi
        logger.warning("Tarmoq xatosi: %s", context.error)
        return
    logger.exception("Kutilmagan xato", exc_info=context.error)


async def post_init(application: Application) -> None:
    """Bot ishga tushganda: bazaga ulanadi va Telegram menyusiga buyruqlarni qo'yadi."""
    db = Database(settings.db_path)
    await db.connect()
    application.bot_data["db"] = db

    # texnik xizmat (eski buyurtmalar, zaxira nusxa) fonda ishlay boshlaydi
    application.bot_data["maintenance"] = asyncio.create_task(
        run_maintenance(db, application.bot, BACKUP_DIR)
    )

    await application.bot.set_my_commands(
        [
            BotCommand(command="start", description="Botni boshlash"),
            BotCommand(command="cancel", description="Amalni bekor qilish"),
            BotCommand(command="help", description="Yordam"),
        ]
    )


async def post_shutdown(application: Application) -> None:
    """Bot to'xtaganda: texnik xizmatni to'xtatadi va bazani to'g'ri yopadi."""
    task: asyncio.Task | None = application.bot_data.get("maintenance")
    if task is not None:
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await task

    db: Database | None = application.bot_data.get("db")
    if db is not None:
        await db.close()


def build_application() -> Application:
    """Botni yig'adi: sozlamalar va barcha handlerlar. Ishga tushirmaydi."""
    application = (
        Application.builder()
        .token(settings.bot_token)
        .defaults(Defaults(parse_mode=ParseMode.HTML))
        # faqat foydalanuvchi ma'lumotlari (savat) va suhbat holatlari saqlanadi;
        # bot_data'da baza ulanishi turadi, uni faylga yozib bo'lmaydi
        .persistence(
            PicklePersistence(
                filepath=STATE_FILE,
                store_data=PersistenceInput(bot_data=False, chat_data=False, callback_data=False),
            )
        )
        # sekin internetda ham uzilib qolmasligi uchun kutish vaqtlari (soniya)
        .connect_timeout(20)
        .read_timeout(30)
        .write_timeout(30)
        .pool_timeout(20)
        .get_updates_connect_timeout(20)
        .get_updates_read_timeout(40)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    # suhbatlar (boshqa handlerlardan oldin turishi shart)
    application.add_handler(build_registration_handler())
    application.add_handler(build_ordering_handler())
    application.add_handler(build_arrival_handler())
    application.add_handler(build_location_handler())
    application.add_handler(build_card_handler())

    # command handlers
    application.add_handler(CommandHandler(command="start", callback=start))
    application.add_handler(CommandHandler(command="help", callback=help_command))
    application.add_handler(CommandHandler(command="stats", callback=stats))

    # callback query handlers (inline tugmalar)
    application.add_handler(
        CallbackQueryHandler(callback=shop_decision, pattern=rf"^{CB_SHOP_DECISION}:")
    )
    application.add_handler(
        CallbackQueryHandler(callback=cancel_order, pattern=rf"^{CB_ORDER_CANCEL}:")
    )
    application.add_handler(
        CallbackQueryHandler(callback=accept_order, pattern=rf"^{CB_ORDER_ACCEPT}:")
    )
    application.add_handler(
        CallbackQueryHandler(callback=request_deposit, pattern=rf"^{CB_DEPOSIT_REQUEST}:")
    )
    application.add_handler(
        CallbackQueryHandler(callback=deposit_paid, pattern=rf"^{CB_DEPOSIT_PAID}:")
    )
    application.add_handler(
        CallbackQueryHandler(callback=complete_order, pattern=rf"^{CB_COMPLETE}:")
    )
    application.add_handler(
        CallbackQueryHandler(
            callback=change_setting, pattern=rf"^({CB_SET_RADIUS}|{CB_SET_MARKUP}):"
        )
    )
    application.add_handler(
        CallbackQueryHandler(callback=announce_decision, pattern=rf"^{CB_ANNOUNCE}:")
    )
    application.add_handler(
        CallbackQueryHandler(callback=clear_card, pattern=rf"^{CB_CLEAR_CARD}$")
    )

    # message handlers
    application.add_handler(MessageHandler(filters=filters.Text([BTN_HELP]), callback=help_command))
    application.add_handler(
        MessageHandler(filters=filters.Text([BTN_MY_ORDERS]), callback=show_my_orders)
    )
    application.add_handler(
        MessageHandler(filters=filters.Text([BTN_INCOMING_ORDERS]), callback=show_incoming_orders)
    )
    application.add_handler(
        MessageHandler(filters=filters.Text([BTN_SHOPPING_LIST]), callback=show_shopping_list)
    )
    application.add_handler(
        MessageHandler(filters=filters.Text([BTN_SHOP_ORDERS]), callback=show_shop_orders)
    )
    application.add_handler(
        MessageHandler(filters=filters.Text([BTN_SHOP_SETTINGS]), callback=show_shop_settings)
    )
    application.add_handler(
        MessageHandler(filters=filters.Text([BTN_GOING_TO_MARKET]), callback=show_announce_preview)
    )

    # boshqa har qanday xabar (oxirida turishi shart)
    application.add_handler(MessageHandler(filters=filters.ALL, callback=unknown_message))

    # error handler
    application.add_error_handler(error_handler)

    return application


def main() -> None:
    setup_logging(settings.log_level)
    application = build_application()
    logger.info("Bot ishga tushdi")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()