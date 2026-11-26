import pytest
import pytest_asyncio

from bot.database.db import Database


@pytest_asyncio.fixture
async def db(tmp_path):
    """Har bir test uchun vaqtinchalik, toza baza."""
    database = Database(tmp_path / "test.db")
    await database.connect()
    yield database
    await database.close()


@pytest.mark.asyncio
async def test_add_and_get_customer(db):
    await db.add_user(1, "Dilnoza", "+998901234567", "customer", 40.1, 65.3)
    user = await db.get_user(1)
    assert user["full_name"] == "Dilnoza"
    assert user["role"] == "customer"
    assert user["shop_status"] is None


@pytest.mark.asyncio
async def test_shop_owner_starts_pending(db):
    await db.add_user(2, "Rustam", "+998907654321", "shop_owner", 40.1, 65.3, shop_name="Baraka")
    user = await db.get_user(2)
    assert user["shop_status"] == "pending"


@pytest.mark.asyncio
async def test_missing_user_returns_none(db):
    assert await db.get_user(999) is None


@pytest.mark.asyncio
async def test_count_users(db):
    await db.add_user(1, "A", "1", "customer")
    await db.add_user(2, "B", "2", "shop_owner", shop_name="Do'kon")
    assert await db.count_users() == {"total": 2, "customers": 1, "shops": 0, "pending": 1}


@pytest.mark.asyncio
async def test_count_users_empty(db):
    assert await db.count_users() == {"total": 0, "customers": 0, "shops": 0, "pending": 0}


@pytest.mark.asyncio
async def test_wrong_role_rejected(db):
    with pytest.raises(Exception):  # noqa: B017 - CHECK cheklovi ishlashini tekshiramiz
        await db.add_user(3, "C", "3", "hacker")


@pytest.mark.asyncio
async def test_set_shop_status_only_once(db):
    await db.add_user(5, "D", "5", "shop_owner", shop_name="Do'kon")
    assert await db.set_shop_status(5, "approved") is True
    # ikkinchi qaror yozilmaydi: so'rov allaqachon ko'rib chiqilgan
    assert await db.set_shop_status(5, "rejected") is False
    assert (await db.get_user(5))["shop_status"] == "approved"


@pytest.mark.asyncio
async def test_set_shop_status_ignores_customer(db):
    await db.add_user(6, "E", "6", "customer")
    assert await db.set_shop_status(6, "approved") is False