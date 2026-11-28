from bot.services.geo import nearest_within
from bot.services.shopping_list import build_shopping_list
from bot.utils.text import split_message


def item(product, norm, qty, unit, price, customer):
    return {
        "product": product,
        "product_norm": norm,
        "quantity": qty,
        "unit": unit,
        "price": price,
        "customer_name": customer,
    }


def test_same_product_is_merged():
    items = [
        item("Shakar", "shakar", 5, "kg", 14000, "Dilnoza"),
        item("shakar ", "shakar", 3, "kg", 14000, "Bekzod"),
        item("Un", "un", 1, "qop", 320000, "Malika"),
    ]
    lines, budget = build_shopping_list(items)

    assert [line.product for line in lines] == ["Shakar", "Un"]  # alifbo tartibida
    assert lines[0].quantity == 8
    assert lines[0].total == 112000
    assert lines[0].buyers == [("Dilnoza", 5), ("Bekzod", 3)]
    assert budget == 112000 + 320000


def test_different_units_are_separate():
    items = [
        item("Shakar", "shakar", 5, "kg", 14000, "A"),
        item("Shakar", "shakar", 1, "qop", 650000, "B"),
    ]
    lines, _ = build_shopping_list(items)
    assert len(lines) == 2


def test_empty_list():
    assert build_shopping_list([]) == ([], 0)


def test_nearest_within_filters_and_sorts():
    shop = (40.10, 65.37)
    points = [
        {"id": "far", "latitude": 40.25, "longitude": 65.60},  # ~25.7 km
        {"id": "b", "latitude": 40.13, "longitude": 65.41},
        {"id": "a", "latitude": 40.112, "longitude": 65.381},
    ]
    result = nearest_within(*shop, points, radius_km=10, limit=10)
    assert [p["id"] for p, _ in result] == ["a", "b"]
    assert result[0][1] < result[1][1]


def test_split_message():
    text = "\n".join(f"qator {i}" for i in range(100))
    parts = split_message(text, limit=100)
    assert all(len(p) <= 100 for p in parts)
    assert "\n".join(parts) == text