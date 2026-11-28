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


# ---------- buyurtmalar ----------

ITEMS = [
    {"product": "Shakar", "product_norm": "shakar", "quantity": 5, "unit": "kg", "price": 14000},
    {"product": "Un", "product_norm": "un", "quantity": 1, "unit": "qop", "price": 320000},
]


@pytest.mark.asyncio
async def test_create_order_with_items(db):
    await db.add_user(1, "A", "1", "customer", 40.1, 65.3)
    order_id = await db.create_order(1, 40.1, 65.3, ITEMS)

    orders = await db.get_customer_orders(1)
    assert len(orders) == 1
    assert orders[0]["id"] == order_id
    assert orders[0]["status"] == "pending"
    assert orders[0]["total_estimate"] == 5 * 14000 + 320000

    items = await db.get_order_items(order_id)
    assert [i["product"] for i in items] == ["Shakar", "Un"]


@pytest.mark.asyncio
async def test_create_order_is_all_or_nothing(db):
    await db.add_user(1, "A", "1", "customer")
    bad_items = [*ITEMS, {**ITEMS[0], "unit": "tonna"}]  # 'tonna' CHECK cheklovidan o'tmaydi
    with pytest.raises(Exception):  # noqa: B017
        await db.create_order(1, 40.1, 65.3, bad_items)
    # yarim buyurtma saqlanib qolmagan
    assert await db.get_customer_orders(1) == []


@pytest.mark.asyncio
async def test_count_active_orders(db):
    await db.add_user(1, "A", "1", "customer")
    await db.create_order(1, 40.1, 65.3, ITEMS)
    order_id = await db.create_order(1, 40.1, 65.3, ITEMS)
    await db.cancel_order(order_id, 1)
    assert await db.count_active_orders(1) == 1


@pytest.mark.asyncio
async def test_cancel_only_own_pending_order(db):
    await db.add_user(1, "A", "1", "customer")
    await db.add_user(2, "B", "2", "customer")
    order_id = await db.create_order(1, 40.1, 65.3, ITEMS)

    assert await db.cancel_order(order_id, 2) is False  # birovning buyurtmasi
    assert await db.cancel_order(order_id, 1) is True
    assert await db.cancel_order(order_id, 1) is False  # allaqachon bekor qilingan




# ---------- do'konchi ----------


@pytest.mark.asyncio
async def test_accept_order_only_once(db):
    await db.add_user(1, "A", "1", "customer")
    await db.add_user(2, "Shop1", "2", "shop_owner", shop_name="S1")
    await db.add_user(3, "Shop2", "3", "shop_owner", shop_name="S2")
    order_id = await db.create_order(1, 40.1, 65.3, ITEMS)

    assert await db.accept_order(order_id, 2) is True
    assert await db.accept_order(order_id, 3) is False  # ikkinchi do'konchi kechikdi
    order = await db.get_order(order_id)
    assert order["shop_id"] == 2
    assert order["status"] == "accepted"


@pytest.mark.asyncio
async def test_pending_orders_in_box(db):
    await db.add_user(1, "Dilnoza", "1", "customer")
    near = await db.create_order(1, 40.11, 65.38, ITEMS)
    await db.create_order(1, 41.30, 69.24, ITEMS)  # uzoqda (Toshkent)

    rows = await db.get_pending_orders_in_box(40.0, 40.2, 65.2, 65.5)
    assert [r["id"] for r in rows] == [near]
    assert rows[0]["customer_name"] == "Dilnoza"


@pytest.mark.asyncio
async def test_cancelled_order_cannot_be_accepted(db):
    await db.add_user(1, "A", "1", "customer")
    await db.add_user(2, "S", "2", "shop_owner", shop_name="S")
    order_id = await db.create_order(1, 40.1, 65.3, ITEMS)
    await db.cancel_order(order_id, 1)
    assert await db.accept_order(order_id, 2) is False


@pytest.mark.asyncio
async def test_shop_accepted_items(db):
    await db.add_user(1, "Dilnoza", "1", "customer")
    await db.add_user(2, "S", "2", "shop_owner", shop_name="S")
    accepted = await db.create_order(1, 40.1, 65.3, ITEMS)
    await db.create_order(1, 40.1, 65.3, ITEMS)  # qabul qilinmagan
    await db.accept_order(accepted, 2)

    rows = await db.get_shop_accepted_items(2)
    assert [r["product"] for r in rows] == ["Shakar", "Un"]
    assert {r["order_id"] for r in rows} == {accepted}