from datetime import date
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
import pytest_asyncio

from bot.database.db import Database
from bot.maintenance import daily_backup, expire_orders
from bot.services.backup import backup_path, prune_backups


@pytest_asyncio.fixture
async def db(tmp_path):
    database = Database(tmp_path / "test.db")
    await database.connect()
    yield database
    await database.close()


def test_backup_path():
    assert backup_path(Path("b"), date(2026, 11, 29)) == Path("b") / "bot-2026-11-29.db"


def test_prune_backups_keeps_newest(tmp_path):
    for day in range(1, 11):
        backup_path(tmp_path, date(2026, 11, day)).touch()
    (tmp_path / "boshqa.txt").touch()  # begona fayllarga tegilmaydi

    removed = prune_backups(tmp_path, keep=7)
    assert len(removed) == 3
    left = sorted(p.name for p in tmp_path.glob("bot-*.db"))
    assert left[0] == "bot-2026-11-04.db" and left[-1] == "bot-2026-11-10.db"
    assert (tmp_path / "boshqa.txt").exists()


@pytest.mark.asyncio
async def test_daily_backup_once_per_day(db, tmp_path):
    backup_dir = tmp_path / "backups"
    first = await daily_backup(db, backup_dir, today=date(2026, 11, 29))
    second = await daily_backup(db, backup_dir, today=date(2026, 11, 29))
    assert first is not None and first.exists()
    assert second is None  # bugungisi bor, qayta olinmaydi


@pytest.mark.asyncio
async def test_expire_orders_notifies_customer(db):
    await db.add_user(1, "Dilnoza", "+998901111111", "customer")
    order_id = await db.create_order(
        1,
        40.1,
        65.3,
        [{"product": "Un", "product_norm": "un", "quantity": 1, "unit": "qop", "price": 300000}],
    )
    await db.conn.execute("UPDATE orders SET created_at = datetime('now', '-8 days')")
    await db.conn.commit()

    bot = AsyncMock()
    assert await expire_orders(db, bot) == 1
    bot.send_message.assert_awaited_once()
    assert bot.send_message.await_args.kwargs["chat_id"] == 1
    assert f"#{order_id}" in bot.send_message.await_args.kwargs["text"]