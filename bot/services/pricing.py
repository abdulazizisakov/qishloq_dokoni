"""Narx va miqdorni foydalanuvchi yozgan matndan tushunish."""

import re

MAX_PRICE = 100_000_000  # 100 mln so'mdan qimmat narx xato deb hisoblanadi
MAX_QUANTITY = 10_000

_CURRENCY_WORDS = ("so'm", "so‘m", "so’m", "som", "sum", "сўм", "сум")


def parse_price(raw: str) -> int | None:
    """Narxni so'mda butun son qilib qaytaradi. Tushunib bo'lmasa None.

    Tushunadigan yozuvlar: 12000, 12 000, 12,000, 12_000, 12.000, 12000.00,
    1.250.000, "12 ming", "12.5 ming", "12000 so'm".
    """
    s = raw.lower().strip()
    for word in _CURRENCY_WORDS:
        s = s.replace(word, "")

    multiplier = 1
    if "ming" in s:
        multiplier = 1000
        s = s.replace("ming", "")

    s = s.replace(" ", "").replace("_", "").replace(",", "")
    # nuqtadan keyin aynan 3 ta raqam kelsa, bu minglik ajratuvchi: 12.000 yoki 1.250.000
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
        s = s.replace(".", "")

    try:
        value = float(s) * multiplier
    except ValueError:
        return None

    if not 0 < value <= MAX_PRICE:
        return None
    return round(value)


def parse_quantity(raw: str) -> float | None:
    """Miqdorni son qilib qaytaradi: "5", "2,5", "1.5". Tushunib bo'lmasa None."""
    s = raw.strip().replace(",", ".")
    try:
        value = float(s)
    except ValueError:
        return None

    if not 0 < value <= MAX_QUANTITY:
        return None
    return value


def format_som(amount: int) -> str:
    """12000 → "12 000 so'm" """
    return f"{amount:,}".replace(",", " ") + " so'm"


def format_quantity(value: float) -> str:
    """5.0 → "5", 2.5 → "2.5" """
    return f"{value:g}"