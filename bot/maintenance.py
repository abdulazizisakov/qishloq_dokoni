"""Fonda ishlaydigan texnik xizmat: eski buyurtmalarni yopish va kunlik zaxira nusxa.

Bot ishga tushganda boshlanadi va har soatda bir marta ishlaydi.
"""

import asyncio
import logging
from datetime import date
from pathlib import Path

from telegram import Bot
from telegram.error import TelegramError

from bot import messages
from bot.constants import BACKUP_KEEP, MAINTENANCE_INTERVAL_SECONDS, ORDER_EXPIRE_DAYS
from bot.database.db import Database
from bot.services.backup import backup_path, prune_backups

logger = logging.getLogger(__name__)


async def expire_orders(db: Database, bot: Bot) -> int:
    """Muddati o'tgan buyurtmalarni yopadi va xaridorlarga xabar beradi."""
    expired = await db.expire_old_orders(ORDER_EXPIRE_DAYS)
    for order in expired:
        try:
            await bot.send_message(
                chat_id=order["customer_id"],
                text=messages.CUSTOMER_ORDER_EXPIRED.format(
                    order_id=order["id"], days=ORDER_EXPIRE_DAYS
                ),
            )
        except TelegramError:
            logger.warning("Xaridorga xabar yuborilmadi: %s", order["customer_id"])
    if expired:
        logger.info("Muddati o'tgan buyurtmalar yopildi: %s ta", len(expired))
    return len(expired)


async def daily_backup(db: Database, backup_dir: Path, today: date | None = None) -> Path | None:
    """Bugungi zaxira nusxa hali yo'q bo'lsa, oladi. Yangi fayl yo'lini qaytaradi."""
    path = backup_path(backup_dir, today or date.today())
    if path.exists():
        return None
    await db.backup(path)
    prune_backups(backup_dir, BACKUP_KEEP)
    logger.info("Zaxira nusxa olindi: %s", path)
    return path


async def run_maintenance(db: Database, bot: Bot, backup_dir: Path) -> None:
    """Cheksiz sikl: har soatda texnik ishlarni bajaradi. Bot to'xtaganda bekor qilinadi."""
    while True:
        try:
            await expire_orders(db, bot)
            await daily_backup(db, backup_dir)
        except Exception:
            # bitta xato butun siklni to'xtatib qo'ymasligi kerak
            logger.exception("Texnik xizmatda xato")
        await asyncio.sleep(MAINTENANCE_INTERVAL_SECONDS)