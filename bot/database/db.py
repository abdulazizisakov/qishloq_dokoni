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