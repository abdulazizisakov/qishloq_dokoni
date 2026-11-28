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




# ---------- buyurtma hayot sikli ----------


async def _accepted_order(db):
    """Yordamchi: xaridor 1, do'konchi 2 va do'konchi qabul qilgan buyurtma."""
    await db.add_user(1, "Dilnoza", "+998901111111", "customer")
    await db.add_user(2, "Rustam", "+998902222222", "shop_owner", shop_name="Baraka")
    order_id = await db.create_order(1, 40.1, 65.3, ITEMS)
    await db.accept_order(order_id, 2)
    return order_id


@pytest.mark.asyncio
async def test_accept_saves_markup_snapshot(db):
    order_id = await _accepted_order(db)
    assert (await db.get_order(order_id))["markup_percent"] == 10


@pytest.mark.asyncio
async def test_deposit_flow_and_shopping_list(db):
    order_id = await _accepted_order(db)
    assert await db.request_deposit(order_id, 2, 86000) is True
    # avans to'lanmaguncha bozor ro'yxatiga kirmaydi
    assert await db.get_shop_accepted_items(2) == []
    assert await db.count_awaiting_deposit(2) == 1

    assert await db.request_deposit(order_id, 3, 1000) is False  # begona do'konchi
    assert await db.mark_deposit_paid(order_id, 2) is True
    assert await db.mark_deposit_paid(order_id, 2) is False  # ikki marta emas
    assert len(await db.get_shop_accepted_items(2)) == 2


@pytest.mark.asyncio
async def test_mark_order_arrived(db):
    order_id = await _accepted_order(db)
    items = await db.get_order_items(order_id)
    prices = {items[0]["id"]: 13000, items[1]["id"]: None}  # un topilmadi

    assert await db.mark_order_arrived(order_id, 3, prices, 65000, 71500) is None  # begona
    assert await db.mark_order_arrived(order_id, 2, prices, 65000, 71500) == "ready"

    order = await db.get_order(order_id)
    assert (order["status"], order["total_actual"], order["total_final"]) == ("ready", 65000, 71500)
    items = await db.get_order_items(order_id)
    assert [(i["price_actual"], i["is_found"]) for i in items] == [(13000, 1), (None, 0)]


@pytest.mark.asyncio
async def test_nothing_found(db):
    order_id = await _accepted_order(db)
    items = await db.get_order_items(order_id)
    prices = {item["id"]: None for item in items}
    assert await db.mark_order_arrived(order_id, 2, prices, 0, 0) == "not_found"


@pytest.mark.asyncio
async def test_complete_order_delivered_and_not_picked(db):
    first = await _accepted_order(db)
    second = await db.create_order(1, 40.1, 65.3, ITEMS)
    await db.accept_order(second, 2)
    for order_id in (first, second):
        items = await db.get_order_items(order_id)
        await db.mark_order_arrived(order_id, 2, {i["id"]: 1000 for i in items}, 6000, 6600)

    assert await db.complete_order(first, 2, delivered=True) is True
    assert await db.complete_order(first, 2, delivered=True) is False  # allaqachon yopilgan
    assert await db.complete_order(second, 2, delivered=False) is True

    assert (await db.get_order(first))["status"] == "delivered"
    assert (await db.get_order(second))["status"] == "not_picked"
    assert (await db.get_user(1))["no_show_count"] == 1
    assert await db.get_shop_orders(2) == []


@pytest.mark.asyncio
async def test_migration_adds_missing_columns(tmp_path):
    """Eski versiyadagi bazaga yangi ustunlar avtomatik qo'shiladi, ma'lumot saqlanadi."""
    import aiosqlite

    path = tmp_path / "old.db"
    async with aiosqlite.connect(path) as conn:  # 10-qadamdagi eski tuzilma (qisqartirilgan)
        await conn.execute(
            "CREATE TABLE users (user_id INTEGER PRIMARY KEY, full_name TEXT NOT NULL, "
            "phone TEXT, role TEXT NOT NULL, shop_name TEXT, shop_status TEXT, village TEXT, "
            "latitude REAL, longitude REAL, radius_km REAL NOT NULL DEFAULT 10, "
            "no_show_count INTEGER NOT NULL DEFAULT 0, is_blocked INTEGER NOT NULL DEFAULT 0, "
            "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
        await conn.execute(
            "INSERT INTO users (user_id, full_name, role) VALUES (7, 'Eski', 'customer')"
        )
        await conn.commit()

    database = Database(path)
    await database.connect()
    user = await database.get_user(7)
    assert user["full_name"] == "Eski"
    assert user["markup_percent"] == 10
    await database.close()


@pytest.mark.asyncio
async def test_get_order_has_customer_details(db):
    order_id = await _accepted_order(db)
    order = await db.get_order(order_id)
    assert order["customer_phone"] == "+998901111111"
    assert order["no_show_count"] == 0




# ---------- manzil, sozlamalar, e'lon ----------


@pytest.mark.asyncio
async def test_update_location_keeps_old_orders(db):
    await db.add_user(1, "Dilnoza", "+998901111111", "customer", 40.1, 65.3)
    order_id = await db.create_order(1, 40.1, 65.3, ITEMS)

    assert await db.update_location(1, 41.0, 66.0) is True
    user = await db.get_user(1)
    assert (user["latitude"], user["longitude"]) == (41.0, 66.0)
    # buyurtma o'zi berilgan nuqtada qoladi
    order = await db.get_order(order_id)
    assert (order["latitude"], order["longitude"]) == (40.1, 65.3)


@pytest.mark.asyncio
async def test_set_radius_and_markup_only_for_shops(db):
    await db.add_user(1, "Dilnoza", "+998901111111", "customer")
    await db.add_user(2, "Rustam", "+998902222222", "shop_owner", shop_name="Baraka")

    assert await db.set_radius(2, 5) is True
    assert await db.set_markup(2, 15) is True
    shop = await db.get_user(2)
    assert (shop["radius_km"], shop["markup_percent"]) == (5, 15)

    assert await db.set_radius(1, 5) is False  # xaridorda bu sozlama yo'q


@pytest.mark.asyncio
async def test_new_markup_applies_only_to_new_orders(db):
    old_order = await _accepted_order(db)  # 10% bilan qabul qilingan
    await db.set_markup(2, 20)
    new_order = await db.create_order(1, 40.1, 65.3, ITEMS)
    await db.accept_order(new_order, 2)

    assert (await db.get_order(old_order))["markup_percent"] == 10
    assert (await db.get_order(new_order))["markup_percent"] == 20


@pytest.mark.asyncio
async def test_get_customers_in_box(db):
    await db.add_user(1, "Yaqin", "1", "customer", 40.10, 65.30)
    await db.add_user(3, "Uzoq", "3", "customer", 45.00, 70.00)
    await db.add_user(4, "Manzilsiz", "4", "customer")
    await db.add_user(2, "Rustam", "2", "shop_owner", 40.10, 65.30, shop_name="Baraka")

    rows = await db.get_customers_in_box(40.0, 40.2, 65.2, 65.4)
    assert [row["user_id"] for row in rows] == [1]  # do'konchi va uzoqdagilar kirmaydi


@pytest.mark.asyncio
async def test_claim_announcement_cooldown(db):
    await db.add_user(2, "Rustam", "2", "shop_owner", shop_name="Baraka")
    assert await db.claim_announcement(2, 12) is True
    assert await db.claim_announcement(2, 12) is False  # 12 soat o'tmagan

    # vaqtni "orqaga suramiz": go'yo oxirgi e'lon 13 soat oldin bo'lgan
    await db.conn.execute(
        "UPDATE users SET last_announced_at = datetime('now', '-13 hours') WHERE user_id = 2"
    )
    await db.conn.commit()
    assert await db.claim_announcement(2, 12) is True



# ---------- texnik xizmat ----------


@pytest.mark.asyncio
async def test_expire_old_orders(db):
    await db.add_user(1, "Dilnoza", "+998901111111", "customer")
    await db.add_user(2, "Rustam", "+998902222222", "shop_owner", shop_name="Baraka")
    old_pending = await db.create_order(1, 40.1, 65.3, ITEMS)
    old_accepted = await db.create_order(1, 40.1, 65.3, ITEMS)
    await db.accept_order(old_accepted, 2)
    fresh = await db.create_order(1, 40.1, 65.3, ITEMS)

    # ikkita buyurtmani 8 kun oldin berilgandek qilamiz
    await db.conn.execute(
        "UPDATE orders SET created_at = datetime('now', '-8 days') WHERE id IN (?, ?)",
        (old_pending, old_accepted),
    )
    await db.conn.commit()

    expired = await db.expire_old_orders(7)
    assert [(row["id"], row["customer_id"]) for row in expired] == [(old_pending, 1)]
    assert (await db.get_order(old_pending))["status"] == "expired"
    assert (await db.get_order(old_accepted))["status"] == "accepted"  # qabul qilingan tegilmaydi
    assert (await db.get_order(fresh))["status"] == "pending"
    assert await db.expire_old_orders(7) == []  # ikkinchi marta hech narsa yo'q


@pytest.mark.asyncio
async def test_backup_copies_data(db, tmp_path):
    await db.add_user(1, "Dilnoza", "+998901111111", "customer")
    target = tmp_path / "backups" / "copy.db"
    await db.backup(target)

    copy = Database(target)
    await copy.connect()
    assert (await copy.get_user(1))["full_name"] == "Dilnoza"
    await copy.close()




@pytest.mark.asyncio
async def test_set_card_only_for_shops(db):
    await db.add_user(1, "Dilnoza", "+998901111111", "customer")
    await db.add_user(2, "Rustam", "+998902222222", "shop_owner", shop_name="Baraka")

    assert await db.set_card(2, "8600123456789012", "Rustam K.") is True
    shop = await db.get_user(2)
    assert (shop["card_number"], shop["card_holder"]) == ("8600123456789012", "Rustam K.")

    assert await db.set_card(2, None, None) is True  # o'chirish
    assert (await db.get_user(2))["card_number"] is None
    assert await db.set_card(1, "8600123456789012", "X") is False  # xaridorda karta yo'q