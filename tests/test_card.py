import pytest

from bot.services.card import format_card, mask_card, parse_card_number


@pytest.mark.parametrize(
    "text",
    ["8600123456789012", "8600 1234 5678 9012", "8600-1234-5678-9012", " 8600 1234 5678 9012 "],
)
def test_parse_card_number_valid(text):
    assert parse_card_number(text) == "8600123456789012"


@pytest.mark.parametrize("text", ["", "8600 1234", "8600 1234 5678 90123", "8600 abcd 5678 9012"])
def test_parse_card_number_invalid(text):
    assert parse_card_number(text) is None


def test_format_and_mask():
    assert format_card("8600123456789012") == "8600 1234 5678 9012"
    assert mask_card("8600123456789012") == "8600 **** **** 9012"