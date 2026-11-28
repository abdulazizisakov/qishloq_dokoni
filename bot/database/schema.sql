-- Qishloq Do'koni ma'lumotlar bazasi tuzilmasi.
-- "IF NOT EXISTS" tufayli bot har safar ishga tushganda xavfsiz bajariladi.

CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY,               -- Telegram ID
    full_name     TEXT    NOT NULL,
    phone         TEXT,
    role          TEXT    NOT NULL CHECK (role IN ('customer', 'shop_owner')),
    shop_name     TEXT,                              -- faqat do'konchi uchun
    shop_status   TEXT    CHECK (shop_status IN ('pending', 'approved', 'rejected')),
    village       TEXT,
    latitude      REAL,
    longitude     REAL,
    radius_km     REAL    NOT NULL DEFAULT 10,
    markup_percent REAL   NOT NULL DEFAULT 10,       -- do'kon ustamasi, foizda
    last_announced_at TEXT,                          -- oxirgi "Bozorga boraman" e'loni
    card_number   TEXT,                              -- avans uchun karta (faqat do'konchi)
    card_holder   TEXT,                              -- karta egasining ismi
    no_show_count INTEGER NOT NULL DEFAULT 0,        -- buyurtmani olib ketmaganlar soni
    is_blocked    INTEGER NOT NULL DEFAULT 0,
    created_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id    INTEGER NOT NULL REFERENCES users (user_id),
    shop_id        INTEGER REFERENCES users (user_id),   -- qabul qilgan do'konchi
    latitude       REAL    NOT NULL,                     -- buyurtma berilgan nuqta
    longitude      REAL    NOT NULL,
    status         TEXT    NOT NULL DEFAULT 'pending' CHECK (status IN (
                       'pending', 'accepted', 'ready', 'delivered',
                       'not_picked', 'not_found', 'cancelled', 'expired')),
    total_estimate INTEGER NOT NULL DEFAULT 0,           -- so'mda
    total_actual   INTEGER,                              -- bozordagi haqiqiy narxlar bilan
    markup_percent REAL,                                 -- qabul qilingan paytdagi ustama
    total_final    INTEGER,                              -- ustama bilan, xaridor to'laydi
    deposit_amount INTEGER NOT NULL DEFAULT 0,           -- so'ralgan avans
    deposit_paid   INTEGER NOT NULL DEFAULT 0,           -- 1 = avans olingan
    created_at     TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    accepted_at    TEXT,
    ready_at       TEXT,
    updated_at     TEXT
);

CREATE TABLE IF NOT EXISTS order_items (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id       INTEGER NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    product        TEXT    NOT NULL,                     -- foydalanuvchi yozgan nom
    product_norm   TEXT    NOT NULL,                     -- normallashtirilgan nom
    quantity       REAL    NOT NULL CHECK (quantity > 0),
    unit           TEXT    NOT NULL CHECK (unit IN ('kg', 'dona', 'litr', 'qop', 'blok')),
    price_estimate INTEGER NOT NULL,                     -- 1 birlik narxi, so'mda
    price_actual   INTEGER,
    is_found       INTEGER NOT NULL DEFAULT 1
);

CREATE INDEX IF NOT EXISTS idx_orders_status ON orders (status);
CREATE INDEX IF NOT EXISTS idx_orders_geo ON orders (latitude, longitude);
CREATE INDEX IF NOT EXISTS idx_order_items_order ON order_items (order_id);