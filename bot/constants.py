"""Loyiha bo'ylab ishlatiladigan o'zgarmas qiymatlar.

Bazadagi qiymatlar ('customer', 'pending' ...) kodda faqat shu nomlar orqali
ishlatiladi. Shunda yozuvdagi xato (masalan 'custmer') darhol ko'zga tashlanadi.
"""

# foydalanuvchi rollari
ROLE_CUSTOMER = "customer"
ROLE_SHOP_OWNER = "shop_owner"

# do'kon holatlari
SHOP_PENDING = "pending"
SHOP_APPROVED = "approved"
SHOP_REJECTED = "rejected"

# do'kon nomi uzunligi
SHOP_NAME_MIN = 2
SHOP_NAME_MAX = 50