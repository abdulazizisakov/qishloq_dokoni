"""Ma'lumotlar bazasi bilan ishlash (SQLite, asinxron)."""

import logging
from pathlib import Path

import aiosqlite

logger = logging.getLogger(__name__)

SCHEMA_PATH = Path(__file__).with_name("schema.sql")

# Eski bazalarga keyinroq qo'shilgan ustunlar: (jadval, ustun, ta'rifi).
# schema.sql yangi bazani to'liq yaratadi, bu ro'yxat esa avvaldan bor bazani yangilaydi.
MIGRATIONS = [
    ("users", "markup_percent", "REAL NOT NULL DEFAULT 10"),
    ("orders", "markup_percent", "REAL"),
    ("orders", "total_final", "INTEGER"),
    ("orders", "deposit_amount", "INTEGER NOT NULL DEFAULT 0"),
    ("orders", "deposit_paid", "INTEGER NOT NULL DEFAULT 0"),
    ("orders", "ready_at", "TEXT"),
    ("users", "last_announced_at", "TEXT"),
    ("users", "card_number", "TEXT"),
    ("users", "card_holder", "TEXT"),
]


class Database:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._conn: aiosqlite.Connection | None = None

    @property
    def conn(self) -> aiosqlite.Connection:
        if self._conn is None:
            raise RuntimeError("Baza ulanmagan. Avval connect() ni chaqiring.")
        return self._conn

    async def connect(self) -> None:
        """Bazaga ulanadi va jadvallarni yaratadi (agar hali yo'q bo'lsa)."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row  # natijani row["ustun"] ko'rinishida olish

        await self._conn.execute("PRAGMA journal_mode = WAL")  # bir vaqtda o'qish/yozish
        await self._conn.execute("PRAGMA foreign_keys = ON")  # jadvallar bog'liqligini tekshirish
        await self._conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        await self._migrate()
        await self._conn.commit()
        logger.info("Baza ulandi: %s", self.path)

    async def _migrate(self) -> None:
        """Yetishmayotgan ustunlarni qo'shadi. Har safar xavfsiz ishga tushadi."""
        for table, column, definition in MIGRATIONS:
            async with self.conn.execute(f"PRAGMA table_info({table})") as cur:
                existing = {row["name"] for row in await cur.fetchall()}
            if column not in existing:
                await self.conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
                logger.info("Migratsiya: %s.%s qo'shildi", table, column)

    async def close(self) -> None:
        if self._conn is not None:
            await self._conn.close()
            self._conn = None
            logger.info("Baza yopildi")

    # ---------- foydalanuvchilar ----------

    async def get_user(self, user_id: int) -> aiosqlite.Row | None:
        async with self.conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cur:
            return await cur.fetchone()

    async def add_user(
        self,
        user_id: int,
        full_name: str,
        phone: str,
        role: str,
        latitude: float | None = None,
        longitude: float | None = None,
        village: str | None = None,
        shop_name: str | None = None,
    ) -> None:
        """Yangi foydalanuvchini qo'shadi, bor bo'lsa ma'lumotlarini yangilaydi."""
        shop_status = "pending" if role == "shop_owner" else None
        await self.conn.execute(
            """
            INSERT INTO users (user_id, full_name, phone, role, shop_name, shop_status,
                               village, latitude, longitude)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (user_id) DO UPDATE SET
                full_name = excluded.full_name,
                phone = excluded.phone,
                role = excluded.role,
                shop_name = excluded.shop_name,
                shop_status = excluded.shop_status,
                village = excluded.village,
                latitude = excluded.latitude,
                longitude = excluded.longitude
            """,
            (user_id, full_name, phone, role, shop_name, shop_status, village, latitude, longitude),
        )
        await self.conn.commit()

    async def set_shop_status(self, user_id: int, status: str) -> bool:
        """Kutilayotgan do'kon so'roviga qaror yozadi.

        Faqat holati hali 'pending' bo'lsa o'zgartiradi. Ikki admin bir vaqtda
        bossa ham, qaror bir marta yoziladi. Qaror yozilgan bo'lsa True qaytaradi.
        """
        cur = await self.conn.execute(
            """
            UPDATE users SET shop_status = ?
            WHERE user_id = ? AND role = 'shop_owner' AND shop_status = 'pending'
            """,
            (status, user_id),
        )
        await self.conn.commit()
        return cur.rowcount == 1

    async def count_users(self) -> dict[str, int]:
        """Statistika: rollar bo'yicha foydalanuvchilar soni."""
        query = """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(role = 'customer'), 0) AS customers,
                COALESCE(SUM(role = 'shop_owner' AND shop_status = 'approved'), 0) AS shops,
                COALESCE(SUM(role = 'shop_owner' AND shop_status = 'pending'), 0) AS pending
            FROM users
        """
        async with self.conn.execute(query) as cur:
            row = await cur.fetchone()
        return dict(row)

    # ---------- buyurtmalar ----------

    async def create_order(
        self, customer_id: int, latitude: float, longitude: float, items: list[dict]
    ) -> int:
        """Buyurtma va uning mahsulotlarini bitta tranzaksiyada saqlaydi. ID qaytaradi.

        items: [{"product", "product_norm", "quantity", "unit", "price"}, ...]
        Biror qadamda xato bo'lsa, hech narsa saqlanmaydi (yarim buyurtma qolmaydi).
        """
        total = sum(round(item["quantity"] * item["price"]) for item in items)
        try:
            cur = await self.conn.execute(
                """
                INSERT INTO orders (customer_id, latitude, longitude, total_estimate)
                VALUES (?, ?, ?, ?)
                """,
                (customer_id, latitude, longitude, total),
            )
            order_id = cur.lastrowid
            await self.conn.executemany(
                """
                INSERT INTO order_items
                    (order_id, product, product_norm, quantity, unit, price_estimate)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        order_id,
                        item["product"],
                        item["product_norm"],
                        item["quantity"],
                        item["unit"],
                        item["price"],
                    )
                    for item in items
                ],
            )
            await self.conn.commit()
        except Exception:
            await self.conn.rollback()
            raise
        return order_id

    async def count_active_orders(self, customer_id: int) -> int:
        """Xaridorning hali yakunlanmagan buyurtmalari soni."""
        query = """
            SELECT COUNT(*) FROM orders
            WHERE customer_id = ? AND status IN ('pending', 'accepted', 'ready')
        """
        async with self.conn.execute(query, (customer_id,)) as cur:
            row = await cur.fetchone()
        return row[0]

    async def get_customer_orders(self, customer_id: int, limit: int = 10) -> list[aiosqlite.Row]:
        """Xaridorning oxirgi buyurtmalari, eng yangisi birinchi."""
        query = """
            SELECT * FROM orders WHERE customer_id = ?
            ORDER BY id DESC LIMIT ?
        """
        async with self.conn.execute(query, (customer_id, limit)) as cur:
            return list(await cur.fetchall())

    async def get_order_items(self, order_id: int) -> list[aiosqlite.Row]:
        async with self.conn.execute(
            "SELECT * FROM order_items WHERE order_id = ? ORDER BY id", (order_id,)
        ) as cur:
            return list(await cur.fetchall())

    async def cancel_order(self, order_id: int, customer_id: int) -> bool:
        """Xaridor o'z buyurtmasini bekor qiladi — faqat hali hech kim qabul qilmagan bo'lsa."""
        cur = await self.conn.execute(
            """
            UPDATE orders SET status = 'cancelled', updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND customer_id = ? AND status = 'pending'
            """,
            (order_id, customer_id),
        )
        await self.conn.commit()
        return cur.rowcount == 1

    # ---------- do'konchi uchun ----------

    async def get_pending_orders_in_box(
        self, lat_min: float, lat_max: float, lon_min: float, lon_max: float
    ) -> list[aiosqlite.Row]:
        """Berilgan "kvadrat" ichidagi kutilayotgan buyurtmalar (xaridor ismi bilan)."""
        query = """
            SELECT o.*, u.full_name AS customer_name, u.no_show_count
            FROM orders o
            JOIN users u ON u.user_id = o.customer_id
            WHERE o.status = 'pending'
              AND o.latitude BETWEEN ? AND ?
              AND o.longitude BETWEEN ? AND ?
            ORDER BY o.id
        """
        async with self.conn.execute(query, (lat_min, lat_max, lon_min, lon_max)) as cur:
            return list(await cur.fetchall())

    async def get_order(self, order_id: int) -> aiosqlite.Row | None:
        """Bitta buyurtma, xaridorning ismi, telefoni va ishonch reytingi bilan."""
        query = """
            SELECT o.*, u.full_name AS customer_name, u.phone AS customer_phone,
                   u.no_show_count
            FROM orders o
            JOIN users u ON u.user_id = o.customer_id
            WHERE o.id = ?
        """
        async with self.conn.execute(query, (order_id,)) as cur:
            return await cur.fetchone()

    async def accept_order(self, order_id: int, shop_id: int) -> bool:
        """Do'konchi buyurtmani qabul qiladi.

        Faqat holati hali 'pending' bo'lsa ishlaydi. Ikki do'konchi bir vaqtda bossa ham,
        buyurtma faqat birinchisiga tushadi. Qabul qilinsa True qaytaradi.
        """
        cur = await self.conn.execute(
            """
            UPDATE orders
            SET status = 'accepted', shop_id = ?,
                markup_percent = (SELECT markup_percent FROM users WHERE user_id = ?),
                accepted_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND status = 'pending'
            """,
            (shop_id, shop_id, order_id),
        )
        await self.conn.commit()
        return cur.rowcount == 1

    async def get_shop_accepted_items(self, shop_id: int) -> list[aiosqlite.Row]:
        """Bozor ro'yxati uchun: qabul qilingan buyurtmalarning mahsulotlari.

        Avans so'ralgan-u, hali to'lanmagan buyurtmalar kirmaydi.
        """
        query = """
            SELECT i.product, i.product_norm, i.quantity, i.unit,
                   i.price_estimate AS price, o.id AS order_id, u.full_name AS customer_name
            FROM order_items i
            JOIN orders o ON o.id = i.order_id
            JOIN users u ON u.user_id = o.customer_id
            WHERE o.shop_id = ? AND o.status = 'accepted'
              AND (o.deposit_amount = 0 OR o.deposit_paid = 1)
            ORDER BY o.id, i.id
        """
        async with self.conn.execute(query, (shop_id,)) as cur:
            return list(await cur.fetchall())

    # ---------- buyurtma hayot sikli ----------

    async def get_shop_orders(self, shop_id: int, limit: int = 10) -> list[aiosqlite.Row]:
        """Do'konchining ishlov berilayotgan buyurtmalari (qabul qilingan yoki do'konda)."""
        query = """
            SELECT o.*, u.full_name AS customer_name, u.phone AS customer_phone,
                   u.no_show_count
            FROM orders o
            JOIN users u ON u.user_id = o.customer_id
            WHERE o.shop_id = ? AND o.status IN ('accepted', 'ready')
            ORDER BY o.id
            LIMIT ?
        """
        async with self.conn.execute(query, (shop_id, limit)) as cur:
            return list(await cur.fetchall())

    async def count_awaiting_deposit(self, shop_id: int) -> int:
        query = """
            SELECT COUNT(*) FROM orders
            WHERE shop_id = ? AND status = 'accepted' AND deposit_amount > 0 AND deposit_paid = 0
        """
        async with self.conn.execute(query, (shop_id,)) as cur:
            row = await cur.fetchone()
        return row[0]

    async def request_deposit(self, order_id: int, shop_id: int, amount: int) -> bool:
        """Do'konchi avans so'raydi (faqat o'z buyurtmasiga, avans hali olinmagan bo'lsa)."""
        cur = await self.conn.execute(
            """
            UPDATE orders SET deposit_amount = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND shop_id = ? AND status = 'accepted' AND deposit_paid = 0
            """,
            (amount, order_id, shop_id),
        )
        await self.conn.commit()
        return cur.rowcount == 1

    async def mark_deposit_paid(self, order_id: int, shop_id: int) -> bool:
        cur = await self.conn.execute(
            """
            UPDATE orders SET deposit_paid = 1, updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND shop_id = ? AND status = 'accepted'
              AND deposit_amount > 0 AND deposit_paid = 0
            """,
            (order_id, shop_id),
        )
        await self.conn.commit()
        return cur.rowcount == 1

    async def mark_order_arrived(
        self,
        order_id: int,
        shop_id: int,
        actual_prices: dict[int, int | None],
        total_actual: int,
        total_final: int,
    ) -> str | None:
        """Bozordan qaytgach: haqiqiy narxlarni yozadi va buyurtmani "do'konda" qiladi.

        actual_prices: {mahsulot_id: haqiqiy narx yoki None (topilmadi)}.
        Hech narsa topilmagan bo'lsa holat 'not_found' bo'ladi.
        Yangi holatni qaytaradi; buyurtma topilmasa yoki bu do'konchiniki bo'lmasa None.
        """
        new_status = "ready" if any(p is not None for p in actual_prices.values()) else "not_found"
        try:
            cur = await self.conn.execute(
                """
                UPDATE orders
                SET status = ?, total_actual = ?, total_final = ?,
                    ready_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
                WHERE id = ? AND shop_id = ? AND status = 'accepted'
                """,
                (new_status, total_actual, total_final, order_id, shop_id),
            )
            if cur.rowcount != 1:
                await self.conn.rollback()
                return None
            await self.conn.executemany(
                """
                UPDATE order_items SET price_actual = ?, is_found = ?
                WHERE id = ? AND order_id = ?
                """,
                [
                    (price, 0 if price is None else 1, item_id, order_id)
                    for item_id, price in actual_prices.items()
                ],
            )
            await self.conn.commit()
        except Exception:
            await self.conn.rollback()
            raise
        return new_status

    async def complete_order(self, order_id: int, shop_id: int, delivered: bool) -> bool:
        """Do'kondagi buyurtmani yopadi: topshirildi yoki olib ketilmadi.

        Olib ketilmagan bo'lsa, xaridorning "olib ketmaganlar" hisoblagichi oshadi.
        """
        status = "delivered" if delivered else "not_picked"
        try:
            cur = await self.conn.execute(
                """
                UPDATE orders SET status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ? AND shop_id = ? AND status = 'ready'
                """,
                (status, order_id, shop_id),
            )
            if cur.rowcount != 1:
                await self.conn.rollback()
                return False
            if not delivered:
                await self.conn.execute(
                    """
                    UPDATE users SET no_show_count = no_show_count + 1
                    WHERE user_id = (SELECT customer_id FROM orders WHERE id = ?)
                    """,
                    (order_id,),
                )
            await self.conn.commit()
        except Exception:
            await self.conn.rollback()
            raise
        return True



    # ---------- sozlamalar va manzil ----------

    async def update_location(self, user_id: int, latitude: float, longitude: float) -> bool:
        """Foydalanuvchining uy yoki do'kon manzilini yangilaydi.

        Avval berilgan buyurtmalar o'z nuqtasini saqlab qoladi: ular alohida yozilgan.
        """
        cur = await self.conn.execute(
            "UPDATE users SET latitude = ?, longitude = ? WHERE user_id = ?",
            (latitude, longitude, user_id),
        )
        await self.conn.commit()
        return cur.rowcount == 1

    async def set_radius(self, user_id: int, radius_km: float) -> bool:
        cur = await self.conn.execute(
            "UPDATE users SET radius_km = ? WHERE user_id = ? AND role = 'shop_owner'",
            (radius_km, user_id),
        )
        await self.conn.commit()
        return cur.rowcount == 1

    async def set_markup(self, user_id: int, markup_percent: float) -> bool:
        """Yangi ustama faqat bundan keyin qabul qilinadigan buyurtmalarga ta'sir qiladi."""
        cur = await self.conn.execute(
            "UPDATE users SET markup_percent = ? WHERE user_id = ? AND role = 'shop_owner'",
            (markup_percent, user_id),
        )
        await self.conn.commit()
        return cur.rowcount == 1

    # ---------- "Bozorga boraman" e'loni ----------

    async def get_customers_in_box(
        self, lat_min: float, lat_max: float, lon_min: float, lon_max: float
    ) -> list[aiosqlite.Row]:
        """Berilgan "kvadrat" ichidagi aholi (bloklanmaganlar)."""
        query = """
            SELECT user_id, full_name, latitude, longitude FROM users
            WHERE role = 'customer' AND is_blocked = 0
              AND latitude BETWEEN ? AND ?
              AND longitude BETWEEN ? AND ?
        """
        async with self.conn.execute(query, (lat_min, lat_max, lon_min, lon_max)) as cur:
            return list(await cur.fetchall())

    async def claim_announcement(self, shop_id: int, cooldown_hours: int) -> bool:
        """E'lon yuborish huquqini oladi: oxirgi e'londan cooldown_hours soat o'tgan bo'lsa.

        Tekshirish va belgilash bitta UPDATE'da: tugma ikki marta bosilsa ham,
        e'lon faqat bir marta yuboriladi.
        """
        cur = await self.conn.execute(
            """
            UPDATE users SET last_announced_at = CURRENT_TIMESTAMP
            WHERE user_id = ? AND role = 'shop_owner'
              AND (last_announced_at IS NULL
                   OR last_announced_at <= datetime('now', ?))
            """,
            (shop_id, f"-{cooldown_hours} hours"),
        )
        await self.conn.commit()
        return cur.rowcount == 1

    
    # ---------- texnik xizmat ----------

    async def expire_old_orders(self, days: int) -> list[aiosqlite.Row]:
        """`days` kundan beri hech kim qabul qilmagan buyurtmalarni 'expired' qiladi.

        Yopilgan buyurtmalarni (id, customer_id) qaytaradi: xaridorlarga xabar berish uchun.
        """
        condition = "status = 'pending' AND created_at <= datetime('now', ?)"
        age = f"-{days} days"
        try:
            async with self.conn.execute(
                f"SELECT id, customer_id FROM orders WHERE {condition}", (age,)
            ) as cur:
                expired = list(await cur.fetchall())
            if expired:
                await self.conn.executemany(
                    """
                    UPDATE orders SET status = 'expired', updated_at = CURRENT_TIMESTAMP
                    WHERE id = ? AND status = 'pending'
                    """,
                    [(row["id"],) for row in expired],
                )
            await self.conn.commit()
        except Exception:
            await self.conn.rollback()
            raise
        return expired

    async def backup(self, target_path: Path) -> None:
        """Bazaning to'liq nusxasini oladi. Bot ishlab turgan paytda ham xavfsiz."""
        target_path.parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(target_path) as target:
            await self.conn.backup(target)


    
    async def set_card(self, user_id: int, number: str | None, holder: str | None) -> bool:
        """Do'konchining avans uchun kartasini saqlaydi. None, None — kartani o'chiradi."""
        cur = await self.conn.execute(
            """
            UPDATE users SET card_number = ?, card_holder = ?
            WHERE user_id = ? AND role = 'shop_owner'
            """,
            (number, holder, user_id),
        )
        await self.conn.commit()
        return cur.rowcount == 1