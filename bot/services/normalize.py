"""Mahsulot nomlarini bir xil ko'rinishga keltirish.

"Shakar", "  SHAKAR ", "Шакар" — bularning hammasi "shakar" bo'ladi. Shunda bozor
ro'yxatida bir xil mahsulotlar bitta qatorga jamlanadi.
"""

import re

# o'zbek kirill yozuvidan lotinga
_CYRILLIC_TO_LATIN = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo",
    "ж": "j", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "x", "ц": "s", "ч": "ch", "ш": "sh", "щ": "sh", "ъ": "'",
    "ы": "i", "ь": "", "э": "e", "ю": "yu", "я": "ya", "ў": "o'", "қ": "q",
    "ғ": "g'", "ҳ": "h",
}  # fmt: skip


def normalize_product(name: str) -> str:
    s = name.lower().strip()
    s = "".join(_CYRILLIC_TO_LATIN.get(ch, ch) for ch in s)
    s = re.sub(r"[‘’ʻʼ`]", "'", s)  # har xil apostroflarni bittasiga
    s = re.sub(r"\s+", " ", s)  # ortiqcha bo'shliqlarni bittasiga
    return s