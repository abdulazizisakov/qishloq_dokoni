"""Botning barcha matnlari. Matnni o'zgartirish uchun faqat shu faylni tahrirlang."""

# ---------- umumiy ----------

WELCOME = (
    "Assalomu alaykum, <b>{name}</b>! 👋\n\n"
    "<b>Qishloq Do'koni</b> — qishloq aholisi va do'kon egasini bog'laydigan bot.\n\n"
    "🏠 <b>Aholi</b> shahardan kerakli narsalarni ro'yxat qilib buyurtma beradi.\n"
    "🏪 <b>Do'konchi</b> butun qishloq buyurtmalarini bitta ro'yxatda oladi "
    "va shahar bozoridan olib keladi.\n"
    "📦 Buyurtmangizni esa do'kondan olib ketasiz.\n\n"
    "Boshlash uchun ro'yxatdan o'ting 👇"
)

WELCOME_BACK = "Xush kelibsiz, <b>{name}</b>! 👋 Kerakli bo'limni tanlang 👇"

HELP = (
    "ℹ️ <b>Yordam</b>\n\n"
    "/start — botni qayta boshlash\n"
    "/cancel — joriy amalni bekor qilish\n"
    "/help — shu yordam\n\n"
    "Savollar bo'lsa, adminga yozing."
)

COMING_SOON = "⏳ Bu bo'lim tez orada ishga tushadi."

UNKNOWN = "Tushunmadim 🤔 Quyidagi tugmalardan foydalaning yoki /help ni bosing."

CANCELLED = "❌ Bekor qilindi."

# ---------- ro'yxatdan o'tish ----------

ALREADY_REGISTERED = "Siz allaqachon ro'yxatdan o'tgansiz ✅"

ASK_PHONE = (
    "📱 <b>1/3-qadam.</b> Telefon raqamingizni yuboring.\n\n"
    "Bu raqam faqat do'konchi buyurtmangizni qabul qilganda unga ko'rsatiladi. "
    "Pastdagi tugmani bosing 👇"
)
PHONE_USE_BUTTON = (
    "Iltimos, raqamni pastdagi «📱 Telefon raqamni yuborish» tugmasi orqali yuboring 👇"
)
PHONE_NOT_YOURS = "Bu boshqa odamning raqami. Iltimos, o'zingizning raqamingizni yuboring 👇"

ASK_ROLE = "👤 <b>2/3-qadam.</b> Siz kimsiz?"
ROLE_USE_BUTTON = "Iltimos, pastdagi tugmalardan birini tanlang 👇"

ASK_SHOP_NAME = "🏪 Do'koningiz nomini yozing (masalan: <i>Baraka do'koni</i>):"
SHOP_NAME_INVALID = (
    "Do'kon nomi {min} tadan {max} tagacha belgidan iborat bo'lsin. Qaytadan yozing:"
)

ASK_LOCATION = (
    "📍 <b>3/3-qadam.</b> {place} joylashuvini yuboring.\n\n"
    "Bu do'konchiga yaqin atrofdagi buyurtmalarni topish uchun kerak. "
    "Aniq manzilingiz boshqalarga ko'rsatilmaydi.\n\n"
    "⚠️ Bu tugma faqat telefondagi Telegram'da ishlaydi."
)
PLACE_HOME = "Uyingiz"
PLACE_SHOP = "Do'koningiz"
LOCATION_USE_BUTTON = (
    "Iltimos, pastdagi «📍 Joylashuvni yuborish» tugmasini bosing 👇\n"
    "Kompyuterda bo'lsangiz, ro'yxatdan o'tishni telefondan davom ettiring."
)

REGISTERED_CUSTOMER = (
    "🎉 Tabriklaymiz, ro'yxatdan o'tdingiz!\n\n"
    "Endi shahardan kerak bo'lgan narsalarga buyurtma bera olasiz."
)
REGISTERED_SHOP = (
    "🎉 So'rovingiz qabul qilindi!\n\n"
    "Do'koningiz admin tomonidan tekshirilmoqda. Tasdiqlangach, sizga xabar keladi "
    "va buyurtmalarni ko'ra boshlaysiz."
)

# ---------- do'konchi holati ----------

SHOP_PENDING = "⏳ Do'koningiz hali admin tomonidan tasdiqlanmagan. Iltimos, kuting."
SHOP_REJECTED = (
    "🚫 Afsuski, do'koningiz tasdiqlanmadi. Batafsil ma'lumot uchun adminga murojaat qiling."
)
SHOP_APPROVED_NOTICE = (
    "✅ Do'koningiz tasdiqlandi!\n\nEndi yaqin atrofdagi buyurtmalarni ko'rib, qabul qila olasiz."
)

# ---------- admin ----------

ADMIN_NEW_SHOP = (
    "🆕 <b>Yangi do'konchi so'rovi</b>\n\n"
    "🏪 Do'kon: <b>{shop_name}</b>\n"
    "👤 Egasi: {full_name}\n"
    "📱 Telefon: {phone}\n"
    "🆔 ID: <code>{user_id}</code>"
)
ADMIN_DECISION_APPROVED = "\n\n✅ <b>Tasdiqlandi</b>"
ADMIN_DECISION_REJECTED = "\n\n🚫 <b>Rad etildi</b>"
ADMIN_ALREADY_DECIDED = "Bu so'rov allaqachon ko'rib chiqilgan."

STATS = (
    "📊 <b>Statistika</b>\n\n"
    "👥 Jami foydalanuvchilar: <b>{total}</b>\n"
    "🏠 Aholi: <b>{customers}</b>\n"
    "🏪 Faol do'konlar: <b>{shops}</b>\n"
    "⏳ Tasdiq kutayotgan do'konlar: <b>{pending}</b>"
)