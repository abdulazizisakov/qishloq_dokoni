"""Do'konchi qabul qilgan buyurtmalardan yagona bozor ro'yxatini tuzish."""

from dataclasses import dataclass, field


@dataclass
class ShoppingLine:
    """Bozor ro'yxatining bitta qatori: bir xil mahsulot, bir xil o'lchov birligi."""

    product: str  # ko'rsatiladigan nom (birinchi xaridor yozgani)
    unit: str
    quantity: float = 0
    total: int = 0
    buyers: list[tuple[str, float]] = field(default_factory=list)


def build_shopping_list(items: list[dict]) -> tuple[list[ShoppingLine], int]:
    """Mahsulotlarni (normallashtirilgan nom, birlik) bo'yicha jamlaydi.

    items: [{"product", "product_norm", "quantity", "unit", "price", "customer_name"}, ...]
    Qaytaradi: (alifbo tartibidagi qatorlar, umumiy budjet).
    Murakkabligi O(n log n): har bir mahsulot bir marta ko'riladi, oxirida saralanadi.
    """
    lines: dict[tuple[str, str], ShoppingLine] = {}
    for item in items:
        key = (item["product_norm"], item["unit"])
        if key not in lines:
            lines[key] = ShoppingLine(product=item["product"], unit=item["unit"])
        line = lines[key]
        line.quantity += item["quantity"]
        line.total += round(item["quantity"] * item["price"])
        line.buyers.append((item["customer_name"], item["quantity"]))

    result = sorted(lines.values(), key=lambda line: line.product.lower())
    budget = sum(line.total for line in result)
    return result, budget