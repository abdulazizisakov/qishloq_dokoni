"""Matn bilan ishlash uchun yordamchi funksiyalar."""

TELEGRAM_LIMIT = 4000  # Telegram chegarasi 4096 belgi, ozgina zaxira qoldiramiz


def split_message(text: str, limit: int = TELEGRAM_LIMIT) -> list[str]:
    """Uzun matnni qatorlar bo'yicha bir nechta xabarga bo'ladi."""
    parts: list[str] = []
    current = ""
    for line in text.split("\n"):
        candidate = f"{current}\n{line}" if current else line
        if len(candidate) > limit and current:
            parts.append(current)
            current = line
        else:
            current = candidate
    if current:
        parts.append(current)
    return parts