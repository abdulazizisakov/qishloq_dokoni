"""Ma'lumotlar bazasi bilan ishlash (SQLite, asinxron)."""

import logging
from pathlib import Path

import aiosqlite

logger = logging.getLogger(__name__)

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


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
        await self._conn.commit()
        logger.info("Baza ulandi: %s", self.path)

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
            SELECT o.*, u.full_name AS customer_name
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
        """Bitta buyurtma, xaridorning ismi va telefoni bilan."""
        query = """
            SELECT o.*, u.full_name AS customer_name, u.phone AS customer_phone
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
                accepted_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND status = 'pending'
            """,
            (shop_id, order_id),
        )
        await self.conn.commit()
        return cur.rowcount == 1

    async def get_shop_accepted_items(self, shop_id: int) -> list[aiosqlite.Row]:
        """Do'konchi qabul qilgan (hali olib kelinmagan) buyurtmalarning barcha mahsulotlari."""
        query = """
            SELECT i.product, i.product_norm, i.quantity, i.unit,
                   i.price_estimate AS price, o.id AS order_id, u.full_name AS customer_name
            FROM order_items i
            JOIN orders o ON o.id = i.order_id
            JOIN users u ON u.user_id = o.customer_id
            WHERE o.shop_id = ? AND o.status = 'accepted'
            ORDER BY o.id, i.id
        """
        async with self.conn.execute(query, (shop_id,)) as cur:
            return list(await cur.fetchall())