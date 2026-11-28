import pytest

from bot.services.billing import (
    amount_to_pay,
    apply_markup,
    compute_totals,
    deposit_for,
    refund_amount,
    round_to_thousand,
)


def test_apply_markup():
    assert apply_markup(100_000, 10) == 110_000
    assert apply_markup(100_000, 0) == 100_000


@pytest.mark.parametrize(
    ("amount", "expected"), [(23_400, 23_000), (23_600, 24_000), (200, 1000), (0, 1000)]
)
def test_round_to_thousand(amount, expected):
    assert round_to_thousand(amount) == expected


def test_deposit_for():
    # 390 000 taxminiy + 10% ustama = 429 000; 20% avans = 85 800 → 86 000
    assert deposit_for(390_000, 10, 20) == 86_000


def test_compute_totals_skips_not_found():
    items = [
        {"quantity": 5, "price_actual": 13_000},
        {"quantity": 1, "price_actual": None},  # topilmadi
        {"quantity": 2.5, "price_actual": 12_000},
    ]
    assert compute_totals(items, 10) == (95_000, 104_500)


def test_amount_to_pay():
    assert amount_to_pay(104_500, 20_000, deposit_paid=True) == 84_500
    assert amount_to_pay(104_500, 20_000, deposit_paid=False) == 104_500
    assert amount_to_pay(10_000, 20_000, deposit_paid=True) == 0


def test_refund_amount():
    # un topilmadi: yakuniy 97 900, avans 91 000 olingan → qaytarish yo'q
    assert refund_amount(97_900, 91_000, deposit_paid=True) == 0
    # hamma narsa topilmasa yoki arzon chiqsa: avans ortib qoladi
    assert refund_amount(30_000, 91_000, deposit_paid=True) == 61_000
    # avans to'lanmagan bo'lsa, qaytariladigan narsa yo'q
    assert refund_amount(30_000, 91_000, deposit_paid=False) == 0