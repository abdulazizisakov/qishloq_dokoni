"""Zaxira nusxa fayllari: nomlash va eskilarini o'chirish."""

from datetime import date
from pathlib import Path

PREFIX = "bot-"
SUFFIX = ".db"


def backup_path(backup_dir: Path, day: date) -> Path:
    """Kunlik zaxira fayl yo'li: data/backups/bot-2026-11-29.db"""
    return backup_dir / f"{PREFIX}{day.isoformat()}{SUFFIX}"


def prune_backups(backup_dir: Path, keep: int) -> list[Path]:
    """Eng yangi `keep` ta nusxani qoldirib, qolganlarini o'chiradi. O'chirilganlarni qaytaradi."""
    # nom ichida sana bor (YYYY-MM-DD), shuning uchun alifbo tartibi = sana tartibi
    files = sorted(backup_dir.glob(f"{PREFIX}*{SUFFIX}"))
    old = files[:-keep] if keep > 0 else files
    for path in old:
        path.unlink()
    return old