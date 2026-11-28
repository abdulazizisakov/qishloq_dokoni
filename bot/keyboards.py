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

from bot.constants import MARKUP_OPTIONS, POPULAR_PRODUCTS, RADIUS_OPTIONS, UNITS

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
BTN_SHOP_ORDERS = "📦 Qabul qilinganlar"
BTN_SHOP_SETTINGS = "⚙️ Sozlamalar"

# ikkala rol uchun
BTN_UPDATE_LOCATION = "📍 Manzilni yangilash"

# buyurtma berish
BTN_ADD_MORE = "➕ Yana qo'shish"
BTN_FINISH_CART = "✅ Yakunlash"
BTN_HOME_ADDRESS = "🏠 Uy manzilim"
BTN_CURRENT_LOCATION = "📍 Hozirgi joylashuvim"
BTN_CONFIRM_ORDER = "✅ Tasdiqlash"

# inline tugmalar uchun callback_data prefikslari
CB_SHOP_DECISION = "shop"
CB_ORDER_CANCEL = "order_cancel"
CB_ORDER_ACCEPT = "order_accept"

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
        [KeyboardButton(text=BTN_SHOP_ORDERS), KeyboardButton(text=BTN_GOING_TO_MARKET)],
        [KeyboardButton(text=BTN_UPDATE_LOCATION), KeyboardButton(text=BTN_SHOP_SETTINGS)],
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


def _rows(texts: list[str], per_row: int) -> list[list[KeyboardButton]]:
    """Tugmalarni har qatorda per_row tadan joylaydi."""
    buttons = [KeyboardButton(text=t) for t in texts]
    return [buttons[i : i + per_row] for i in range(0, len(buttons), per_row)]


product_keyboard = ReplyKeyboardMarkup(
    keyboard=[*_rows(list(POPULAR_PRODUCTS), 2), [KeyboardButton(text=BTN_CANCEL)]],
    resize_keyboard=True,
)

unit_keyboard = ReplyKeyboardMarkup(
    keyboard=[*_rows(list(UNITS), 3), [KeyboardButton(text=BTN_CANCEL)]],
    resize_keyboard=True,
)

cart_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=BTN_ADD_MORE), KeyboardButton(text=BTN_FINISH_CART)],
        [KeyboardButton(text=BTN_CANCEL)],
    ],
    resize_keyboard=True,
)

address_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=BTN_HOME_ADDRESS)],
        [KeyboardButton(text=BTN_CURRENT_LOCATION, request_location=True)],
        [KeyboardButton(text=BTN_CANCEL)],
    ],
    resize_keyboard=True,
)

confirm_keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text=BTN_CONFIRM_ORDER)], [KeyboardButton(text=BTN_CANCEL)]],
    resize_keyboard=True,
)


def order_cancel_keyboard(order_id: int) -> InlineKeyboardMarkup:
    """Kutilayotgan buyurtma ostidagi "Bekor qilish" tugmasi."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="❌ Bekor qilish", callback_data=f"{CB_ORDER_CANCEL}:{order_id}"
                )
            ]
        ]
    )


def order_accept_keyboard(order_id: int) -> InlineKeyboardMarkup:
    """Do'konchi uchun: yangi buyurtma ostidagi "Qabul qilaman" tugmasi."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Qabul qilaman", callback_data=f"{CB_ORDER_ACCEPT}:{order_id}"
                )
            ]
        ]
    )


# ---------- buyurtma hayot sikli (do'konchi) ----------

CB_DEPOSIT_REQUEST = "dep_req"  # dep_req:<order_id>:<foiz>
CB_DEPOSIT_PAID = "dep_paid"  # dep_paid:<order_id>
CB_ARRIVED = "arrived"  # arrived:<order_id>
CB_COMPLETE = "complete"  # complete:<order_id>:<delivered|not_picked>

DEPOSIT_OPTIONS = (20, 50)

BTN_PRICE_AS_ESTIMATED = "✅ Taxminiy narx to'g'ri"
BTN_NOT_FOUND = "🔍 Topilmadi"
BTN_CONFIRM_ARRIVAL = "📦 Do'konga keldi"

actual_price_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=BTN_PRICE_AS_ESTIMATED), KeyboardButton(text=BTN_NOT_FOUND)],
        [KeyboardButton(text=BTN_CANCEL)],
    ],
    resize_keyboard=True,
)

confirm_arrival_keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text=BTN_CONFIRM_ARRIVAL)], [KeyboardButton(text=BTN_CANCEL)]],
    resize_keyboard=True,
)


def shop_order_keyboard(order) -> InlineKeyboardMarkup | None:
    """Do'konchidagi buyurtma kartasi ostidagi tugmalar — buyurtma holatiga qarab."""
    order_id = order["id"]
    rows: list[list[InlineKeyboardButton]] = []

    if order["status"] == "accepted":
        if order["deposit_amount"] == 0:
            rows.append(
                [
                    InlineKeyboardButton(
                        text=f"💵 Avans {pct}%",
                        callback_data=f"{CB_DEPOSIT_REQUEST}:{order_id}:{pct}",
                    )
                    for pct in DEPOSIT_OPTIONS
                ]
            )
        elif not order["deposit_paid"]:
            rows.append(
                [
                    InlineKeyboardButton(
                        text="✅ Avans olindi", callback_data=f"{CB_DEPOSIT_PAID}:{order_id}"
                    )
                ]
            )
        rows.append(
            [
                InlineKeyboardButton(
                    text="🧾 Bozordan keldim", callback_data=f"{CB_ARRIVED}:{order_id}"
                )
            ]
        )
    elif order["status"] == "ready":
        rows.append(
            [
                InlineKeyboardButton(
                    text="✔️ Topshirildi", callback_data=f"{CB_COMPLETE}:{order_id}:delivered"
                ),
                InlineKeyboardButton(
                    text="⚠️ Olib ketilmadi", callback_data=f"{CB_COMPLETE}:{order_id}:not_picked"
                ),
            ]
        )

    return InlineKeyboardMarkup(inline_keyboard=rows) if rows else None


# ---------- do'kon sozlamalari va e'lon ----------

CB_SET_RADIUS = "set_radius"  # set_radius:<km>
CB_SET_MARKUP = "set_markup"  # set_markup:<foiz>
CB_ANNOUNCE = "announce"  # announce:send yoki announce:cancel
CB_SET_CARD = "set_card"
CB_CLEAR_CARD = "clear_card"


def _option_button(text: str, selected: bool, callback_data: str) -> InlineKeyboardButton:
    """Tanlangan qiymat oldiga ✓ belgisi qo'yiladi."""
    return InlineKeyboardButton(text=f"✓ {text}" if selected else text, callback_data=callback_data)


def shop_settings_keyboard(
    radius_km: float, markup_percent: float, has_card: bool = False
) -> InlineKeyboardMarkup:
    """Radius va ustamani tanlash, avans kartasini kiritish tugmalari."""
    card_row = [InlineKeyboardButton(text="💳 Karta raqami", callback_data=CB_SET_CARD)]
    if has_card:
        card_row.append(
            InlineKeyboardButton(text="🗑 Kartani o'chirish", callback_data=CB_CLEAR_CARD)
        )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                _option_button(f"{km} km", km == radius_km, f"{CB_SET_RADIUS}:{km}")
                for km in RADIUS_OPTIONS
            ],
            [
                _option_button(f"{pct}%", pct == markup_percent, f"{CB_SET_MARKUP}:{pct}")
                for pct in MARKUP_OPTIONS
            ],
            card_row,
        ]
    )


announce_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="📢 Ha, yuborilsin", callback_data=f"{CB_ANNOUNCE}:send"),
            InlineKeyboardButton(text="❌ Yo'q", callback_data=f"{CB_ANNOUNCE}:cancel"),
        ]
    ]
)