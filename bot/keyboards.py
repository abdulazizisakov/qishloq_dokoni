"""Botdagi barcha tugmalar.

Tugma matnlari alohida o'zgarmas (konstanta) qilib yozilgan: bir xil matn ham
tugmada, ham handler filtrida ishlatiladi. Shunda ular hech qachon farq qilmaydi.
"""

from telegram import KeyboardButton, ReplyKeyboardMarkup

# tugma matnlari
BTN_REGISTER = "📝 Ro'yxatdan o'tish"
BTN_HELP = "ℹ️ Yordam"

# klaviaturalar
start_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=BTN_REGISTER)],
        [KeyboardButton(text=BTN_HELP)],
    ],
    resize_keyboard=True,
)