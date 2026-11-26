"""Botdagi barcha tugmalar.

Tugma matnlari alohida o'zgarmas (konstanta) qilib yozilgan: bir xil matn ham
tugmada, ham handler filtrida ishlatiladi. Shunda ular hech qachon farq qilmaydi.
"""

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

# ---------- tugma matnlari ----------

# umumiy
BTN_REGISTER = "📝 Ro'yxatdan o'tish"
BTN_HELP = "ℹ️ Yordam"
BTN_CANCEL = "❌ Bekor qilish"

# ro'yxatdan o'tish
BTN_SEND_PHONE = "📱 Telefon raqamni yuborish"
BTN_ROLE_CUSTOMER = "🏠 Qishloq aholisi"
BTN_ROLE_SHOP = "🏪 Do'kon egasi"
BTN_SEND_LOCATION = "📍 Joylashuvni yuborish"

# aholi menyusi
BTN_NEW_ORDER = "🛒 Buyurtma berish"
BTN_MY_ORDERS = "📦 Mening buyurtmalarim"

# do'konchi menyusi
BTN_INCOMING_ORDERS = "📋 Yangi buyurtmalar"
BTN_SHOPPING_LIST = "🧾 Bozor ro'yxati"
BTN_GOING_TO_MARKET = "📢 Bozorga boraman"

# ikkala rol uchun
BTN_UPDATE_LOCATION = "📍 Manzilni yangilash"

# inline tugmalar uchun callback_data prefiksi
CB_SHOP_DECISION = "shop"

# ---------- klaviaturalar ----------

start_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=BTN_REGISTER)],
        [KeyboardButton(text=BTN_HELP)],
    ],
    resize_keyboard=True,
)

phone_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=BTN_SEND_PHONE, request_contact=True)],
        [KeyboardButton(text=BTN_CANCEL)],
    ],
    resize_keyboard=True,
)

role_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=BTN_ROLE_CUSTOMER), KeyboardButton(text=BTN_ROLE_SHOP)],
        [KeyboardButton(text=BTN_CANCEL)],
    ],
    resize_keyboard=True,
)

cancel_keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text=BTN_CANCEL)]],
    resize_keyboard=True,
)

location_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=BTN_SEND_LOCATION, request_location=True)],
        [KeyboardButton(text=BTN_CANCEL)],
    ],
    resize_keyboard=True,
)

customer_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=BTN_NEW_ORDER)],
        [KeyboardButton(text=BTN_MY_ORDERS), KeyboardButton(text=BTN_UPDATE_LOCATION)],
        [KeyboardButton(text=BTN_HELP)],
    ],
    resize_keyboard=True,
)

shop_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=BTN_INCOMING_ORDERS), KeyboardButton(text=BTN_SHOPPING_LIST)],
        [KeyboardButton(text=BTN_GOING_TO_MARKET), KeyboardButton(text=BTN_UPDATE_LOCATION)],
        [KeyboardButton(text=BTN_HELP)],
    ],
    resize_keyboard=True,
)


def shop_decision_keyboard(user_id: int) -> InlineKeyboardMarkup:
    """Admin uchun: do'konchi so'rovini tasdiqlash yoki rad etish tugmalari."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Tasdiqlash", callback_data=f"{CB_SHOP_DECISION}:approve:{user_id}"
                ),
                InlineKeyboardButton(
                    text="🚫 Rad etish", callback_data=f"{CB_SHOP_DECISION}:reject:{user_id}"
                ),
            ]
        ]
    )