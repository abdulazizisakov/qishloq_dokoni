import pytest

from bot.services.geo import bounding_box, haversine
from bot.services.normalize import normalize_product
from bot.services.pricing import format_quantity, format_som, parse_price, parse_quantity

# ---------- masofa ----------


def test_haversine_same_point():
    assert haversine(40.0, 65.0, 40.0, 65.0) == 0


def test_haversine_tashkent_samarkand():
    assert haversine(41.2995, 69.2401, 39.6542, 66.9597) == pytest.approx(265.8, abs=0.1)


def test_bounding_box_contains_near_point():
    lat_min, lat_max, lon_min, lon_max = bounding_box(40.10, 65.37, 10)
    assert lat_min < 40.112 < lat_max and lon_min < 65.381 < lon_max


def test_bounding_box_excludes_far_point():
    lat_min, lat_max, lon_min, lon_max = bounding_box(40.10, 65.37, 10)
    assert not (lat_min < 40.25 < lat_max and lon_min < 65.60 < lon_max)


# ---------- narx ----------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("12000", 12000),
        ("12 000", 12000),
        ("12,000", 12000),
        ("12_000", 12000),
        ("12.000", 12000),
        ("12000.00", 12000),
        ("1.250.000", 1250000),
        ("12 ming", 12000),
        ("12.5 ming", 12500),
        ("12000 so'm", 12000),
    ],
)
def test_parse_price(raw, expected):
    assert parse_price(raw) == expected


@pytest.mark.parametrize("raw", ["o'n ming", "-500", "0", "", "abc", "999999999999"])
def test_parse_price_invalid(raw):
    assert parse_price(raw) is None


# ---------- miqdor ----------


@pytest.mark.parametrize(("raw", "expected"), [("5", 5.0), ("2,5", 2.5), (" 1.5 ", 1.5)])
def test_parse_quantity(raw, expected):
    assert parse_quantity(raw) == expected


@pytest.mark.parametrize("raw", ["0", "-3", "besh", "", "100000"])
def test_parse_quantity_invalid(raw):
    assert parse_quantity(raw) is None


# ---------- formatlash ----------


def test_format_som():
    assert format_som(1250000) == "1 250 000 so'm"


def test_format_quantity():
    assert format_quantity(5.0) == "5"
    assert format_quantity(2.5) == "2.5"


# ---------- nomlar ----------


@pytest.mark.parametrize("raw", ["Shakar", "  shakar ", "SHAKAR", "Шакар"])
def test_normalize_product(raw):
    assert normalize_product(raw) == "shakar"


def test_normalize_cyrillic_special_letters():
    assert normalize_product("Ўсимлик   ёғи") == "o'simlik yog'i"