"""Pul bilan bog'liq hisob-kitoblar: ustama, avans, yakuniy summa."""


def apply_markup(amount: int, percent: float) -> int:
    """Summaga do'kon ustamasini qo'shadi: 100 000 + 10% → 110 000."""
    return round(amount * (1 + percent / 100))


def round_to_thousand(amount: float) -> int:
    """Eng yaqin mingga yaxlitlaydi (kamida 1000): 23 400 → 23 000, 23 600 → 24 000."""
    return max(1000, int((amount + 500) // 1000) * 1000)


def deposit_for(total_estimate: int, markup_percent: float, deposit_percent: int) -> int:
    """Avans summasi: ustama bilan hisoblangan taxminiy narxning foizi, mingga yaxlitlangan."""
    return round_to_thousand(apply_markup(total_estimate, markup_percent) * deposit_percent / 100)


def compute_totals(items: list[dict], markup_percent: float) -> tuple[int, int]:
    """Haqiqiy narxlar bo'yicha (bozordagi jami, ustama bilan jami) qaytaradi.

    items: [{"quantity", "price_actual"}, ...]; topilmagan mahsulotda price_actual = None.
    """
    total_actual = sum(
        round(item["quantity"] * item["price_actual"])
        for item in items
        if item["price_actual"] is not None
    )
    return total_actual, apply_markup(total_actual, markup_percent)


def amount_to_pay(total_final: int, deposit_amount: int, deposit_paid: bool) -> int:
    """Xaridor do'konda to'laydigan qoldiq: yakuniy summa minus to'langan avans."""
    paid = deposit_amount if deposit_paid else 0
    return max(0, total_final - paid)


def refund_amount(total_final: int, deposit_amount: int, deposit_paid: bool) -> int:
    """Avans yakuniy summadan oshib ketsa, do'konchi xaridorga qaytaradigan farq."""
    paid = deposit_amount if deposit_paid else 0
    return max(0, paid - total_final)