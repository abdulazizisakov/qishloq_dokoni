"""Bank karta raqami: tekshirish va chiroyli ko'rsatish."""

import re

CARD_LENGTH = 16


def parse_card_number(text: str) -> str | None:
    """'8600 1234-5678 9012' → '8600123456789012'. Noto'g'ri bo'lsa None.

    Uzcard, Humo, Visa va Mastercard kartalari 16 xonali.
    """
    digits = re.sub(r"[\s\-]", "", text or "")
    if len(digits) != CARD_LENGTH or not digits.isdigit():
        return None
    return digits


def format_card(number: str) -> str:
    """'8600123456789012' → '8600 1234 5678 9012'"""
    return " ".join(number[i : i + 4] for i in range(0, len(number), 4))


def mask_card(number: str) -> str:
    """'8600123456789012' → '8600 **** **** 9012' (sozlamalarda ko'rsatish uchun)."""
    return f"{number[:4]} **** **** {number[-4:]}"