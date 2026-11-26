"""Loyiha sozlamalari: .env faylidan o'qiladi va tekshiriladi."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def _parse_admin_ids(raw: str) -> tuple[int, ...]:
    """'111, 222' ko'rinishidagi qatorni (111, 222) ga aylantiradi."""
    try:
        return tuple(int(x) for x in raw.split(",") if x.strip())
    except ValueError as exc:
        msg = "ADMIN_IDS faqat vergul bilan ajratilgan sonlardan iborat bo'lsin"
        raise RuntimeError(msg) from exc


@dataclass(frozen=True)
class Settings:
    bot_token: str
    admin_ids: tuple[int, ...]
    db_path: Path
    default_radius_km: float
    log_level: str


def load_settings() -> Settings:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token or ":" not in token:
        raise RuntimeError("BOT_TOKEN topilmadi yoki noto'g'ri. .env faylini tekshiring.")

    return Settings(
        bot_token=token,
        admin_ids=_parse_admin_ids(os.getenv("ADMIN_IDS", "")),
        db_path=Path(os.getenv("DB_PATH", "data/bot.db")),
        default_radius_km=float(os.getenv("DEFAULT_RADIUS_KM", "10")),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    )


settings = load_settings()