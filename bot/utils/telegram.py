"""Telegram'ga xabar yuborish uchun yordamchi funksiyalar."""

import logging

from telegram import Update
from telegram.error import TimedOut

logger = logging.getLogger(__name__)


async def safe_reply(update: Update, text: str, reply_markup=None) -> None:
    """Javob yuboradi. Telegram javobi kechiksa (TimedOut), suhbatni to'xtatmaydi.

    TimedOut ko'pincha "xabar yetib bordi, lekin tasdig'i kechikdi" degani. Agar bu xato
    tashlab yuborilsa, ConversationHandler keyingi bosqichga o'tmay qoladi, foydalanuvchi
    esa xabarni ko'rgan bo'ladi — suhbat "adashib" qoladi. Shuning uchun uni ushlaymiz.
    """
    try:
        await update.effective_message.reply_text(text=text, reply_markup=reply_markup)
    except TimedOut:
        logger.warning("Javob kechikdi (chat %s), suhbat davom etadi", update.effective_chat.id)