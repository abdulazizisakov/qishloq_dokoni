"""Loyiha bo'ylab ishlatiladigan o'zgarmas qiymatlar.

Bazadagi qiymatlar ('customer', 'pending' ...) kodda faqat shu nomlar orqali
ishlatiladi. Shunda yozuvdagi xato (masalan 'custmer') darhol ko'zga tashlanadi.
"""

# foydalanuvchi rollari
ROLE_CUSTOMER = "customer"
ROLE_SHOP_OWNER = "shop_owner"

# do'kon holatlari
SHOP_PENDING = "pending"
SHOP_APPROVED = "approved"
SHOP_REJECTED = "rejected"

# do'kon nomi uzunligi
SHOP_NAME_MIN = 2
SHOP_NAME_MAX = 50

# ---------- buyurtmalar ----------

# buyurtma holatlari
ORDER_PENDING = "pending"
ORDER_ACCEPTED = "accepted"
ORDER_READY = "ready"
ORDER_DELIVERED = "delivered"
ORDER_NOT_PICKED = "not_picked"
ORDER_NOT_FOUND = "not_found"
ORDER_CANCELLED = "cancelled"
ORDER_EXPIRED = "expired"

# foydalanuvchiga ko'rsatiladigan nomlari
ORDER_STATUS_LABELS = {
    ORDER_PENDING: "⏳ Kutilmoqda",
    ORDER_ACCEPTED: "🤝 Qabul qilindi",
    ORDER_READY: "📦 Do'konda",
    ORDER_DELIVERED: "✅ Topshirildi",
    ORDER_NOT_PICKED: "⚠️ Olib ketilmadi",
    ORDER_NOT_FOUND: "🔍 Topilmadi",
    ORDER_CANCELLED: "❌ Bekor qilindi",
    ORDER_EXPIRED: "⌛ Muddati o'tdi",
}

# hali yakunlanmagan buyurtmalar
ACTIVE_ORDER_STATUSES = (ORDER_PENDING, ORDER_ACCEPTED, ORDER_READY)

UNITS = ("kg", "dona", "litr", "qop", "blok")

# eng ko'p olinadigan mahsulotlar (tugma qilib ko'rsatiladi)
POPULAR_PRODUCTS = (
    "Shakar",
    "Un",
    "O'simlik yog'i",
    "Guruch",
    "Choy",
    "Tuz",
    "Makaron",
    "Kir sovun",
)

PRODUCT_NAME_MIN = 2
PRODUCT_NAME_MAX = 50
MAX_CART_ITEMS = 15
MAX_ACTIVE_ORDERS = 5



# ---------- do'kon sozlamalari ----------

RADIUS_OPTIONS = (3, 5, 10, 15, 20)  # km
MARKUP_OPTIONS = (0, 5, 10, 15, 20)  # foiz

# "Bozorga boraman" e'lonini qayta yuborish uchun kamida shuncha soat o'tishi kerak
ANNOUNCE_COOLDOWN_HOURS = 12



# ---------- texnik xizmat ----------

ORDER_EXPIRE_DAYS = 7  # shuncha kun hech kim qabul qilmagan buyurtma yopiladi
BACKUP_KEEP = 7  # nechta kunlik zaxira nusxa saqlanadi
MAINTENANCE_INTERVAL_SECONDS = 60 * 60  # tekshiruv har soatda

# karta egasining ismi uzunligi
CARD_HOLDER_MIN = 2
CARD_HOLDER_MAX = 40