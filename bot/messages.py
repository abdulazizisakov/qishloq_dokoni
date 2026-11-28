"""Botning barcha matnlari. Matnni o'zgartirish uchun faqat shu faylni tahrirlang."""

# ---------- umumiy ----------

WELCOME = (
    "Assalomu alaykum, <b>{name}</b>! 👋\n\n"
    "<b>Qishloq Do'koni</b> — qishloq aholisi va do'kon egasini bog'laydigan bot.\n\n"
    "🏠 <b>Aholi</b> shahardan kerakli narsalarni ro'yxat qilib buyurtma beradi.\n"
    "🏪 <b>Do'konchi</b> butun qishloq buyurtmalarini bitta ro'yxatda oladi "
    "va shahar bozoridan olib keladi.\n"
    "📦 Buyurtmangizni esa do'kondan olib ketasiz.\n\n"
    "Boshlash uchun ro'yxatdan o'ting 👇"
)

WELCOME_BACK = "Xush kelibsiz, <b>{name}</b>! 👋 Kerakli bo'limni tanlang 👇"

HELP = (
    "ℹ️ <b>Yordam</b>\n\n"
    "/start — botni qayta boshlash\n"
    "/cancel — joriy amalni bekor qilish\n"
    "/help — shu yordam\n\n"
    "Savollar bo'lsa, adminga yozing."
)

COMING_SOON = "⏳ Bu bo'lim tez orada ishga tushadi."

UNKNOWN = "Tushunmadim 🤔 Quyidagi tugmalardan foydalaning yoki /help ni bosing."

CANCELLED = "❌ Bekor qilindi."

# ---------- ro'yxatdan o'tish ----------

ALREADY_REGISTERED = "Siz allaqachon ro'yxatdan o'tgansiz ✅"

ASK_PHONE = (
    "📱 <b>1/3-qadam.</b> Telefon raqamingizni yuboring.\n\n"
    "Bu raqam faqat do'konchi buyurtmangizni qabul qilganda unga ko'rsatiladi. "
    "Pastdagi tugmani bosing 👇"
)
PHONE_USE_BUTTON = (
    "Iltimos, raqamni pastdagi «📱 Telefon raqamni yuborish» tugmasi orqali yuboring 👇"
)
PHONE_NOT_YOURS = "Bu boshqa odamning raqami. Iltimos, o'zingizning raqamingizni yuboring 👇"

ASK_ROLE = "👤 <b>2/3-qadam.</b> Siz kimsiz?"
ROLE_USE_BUTTON = "Iltimos, pastdagi tugmalardan birini tanlang 👇"

ASK_SHOP_NAME = "🏪 Do'koningiz nomini yozing (masalan: <i>Baraka do'koni</i>):"
SHOP_NAME_INVALID = (
    "Do'kon nomi {min} tadan {max} tagacha belgidan iborat bo'lsin. Qaytadan yozing:"
)

ASK_LOCATION = (
    "📍 <b>3/3-qadam.</b> {place} joylashuvini yuboring.\n\n"
    "Bu do'konchiga yaqin atrofdagi buyurtmalarni topish uchun kerak. "
    "Aniq manzilingiz boshqalarga ko'rsatilmaydi.\n\n"
    "⚠️ Bu tugma faqat telefondagi Telegram'da ishlaydi."
)
PLACE_HOME = "Uyingiz"
PLACE_SHOP = "Do'koningiz"
LOCATION_USE_BUTTON = (
    "Iltimos, pastdagi «📍 Joylashuvni yuborish» tugmasini bosing 👇\n"
    "Kompyuterda bo'lsangiz, ro'yxatdan o'tishni telefondan davom ettiring."
)

REGISTERED_CUSTOMER = (
    "🎉 Tabriklaymiz, ro'yxatdan o'tdingiz!\n\n"
    "Endi shahardan kerak bo'lgan narsalarga buyurtma bera olasiz."
)
REGISTERED_SHOP = (
    "🎉 So'rovingiz qabul qilindi!\n\n"
    "Do'koningiz admin tomonidan tekshirilmoqda. Tasdiqlangach, sizga xabar keladi "
    "va buyurtmalarni ko'ra boshlaysiz."
)

# ---------- do'konchi holati ----------

SHOP_PENDING = "⏳ Do'koningiz hali admin tomonidan tasdiqlanmagan. Iltimos, kuting."
SHOP_REJECTED = (
    "🚫 Afsuski, do'koningiz tasdiqlanmadi. Batafsil ma'lumot uchun adminga murojaat qiling."
)
SHOP_APPROVED_NOTICE = (
    "✅ Do'koningiz tasdiqlandi!\n\nEndi yaqin atrofdagi buyurtmalarni ko'rib, qabul qila olasiz."
)

# ---------- buyurtma berish ----------

NOT_REGISTERED = "Avval ro'yxatdan o'ting: /start"
TOO_MANY_ACTIVE_ORDERS = (
    "Sizda {count} ta yakunlanmagan buyurtma bor. Yangisini berishdan oldin "
    "ulardan biri yakunlanishini kuting yoki «📦 Mening buyurtmalarim» bo'limida bekor qiling."
)

ASK_PRODUCT = (
    "🛒 <b>Mahsulot nomini yozing</b> yoki pastdagi tugmalardan tanlang 👇\n"
    "<i>Masalan: Shakar, Un, Kir sovun</i>"
)
PRODUCT_NAME_INVALID = "Mahsulot nomi {min} tadan {max} tagacha belgidan iborat bo'lsin:"
TEXT_ONLY = "Iltimos, matn bilan yozing ✍️"

ASK_QUANTITY = "🔢 <b>{product}</b> qancha kerak? Faqat sonini yozing (masalan: 5 yoki 2,5):"
QUANTITY_INVALID = "Miqdorni son bilan yozing, masalan: 5 yoki 2,5"

ASK_UNIT = "📏 O'lchov birligini tanlang:"
UNIT_USE_BUTTON = "Iltimos, o'lchov birligini pastdagi tugmalardan tanlang 👇"

ASK_PRICE = (
    "💰 1 {unit} <b>{product}</b>ning taxminiy narxini yozing.\n"
    "<i>Masalan: 14000, 14.000 yoki 14 ming</i>"
)
PRICE_INVALID = "Narxni tushunmadim. Raqam bilan yozing, masalan: 14000 yoki 14 ming"

CART_TITLE = "🧺 <b>Savatingiz:</b>\n\n"
CART_LINE = "{n}. {product} — {qty} {unit} × {price} = <b>{total}</b>\n"
CART_TOTAL = "\n💰 Taxminiy jami: <b>{total}</b>"
CART_NEXT = "\n\nYana mahsulot qo'shasizmi yoki buyurtmani yakunlaysizmi?"
CART_FULL = "Bitta buyurtmada ko'pi bilan {max} ta mahsulot bo'lishi mumkin. Buyurtmani yakunlang."
CART_USE_BUTTON = "Iltimos, pastdagi tugmalardan birini tanlang 👇"

ASK_ADDRESS = (
    "📍 Buyurtma qayerga bog'lansin?\n\n"
    "Odatda <b>uy manzilingiz</b> tanlanadi. Hozir boshqa joyda bo'lsangiz, "
    "<b>hozirgi joylashuvingizni</b> yuboring."
)
ADDRESS_USE_BUTTON = "Iltimos, pastdagi tugmalardan birini tanlang 👇"

CONFIRM_ORDER = "Buyurtmani tasdiqlaysizmi?"
CONFIRM_USE_BUTTON = "Buyurtmani tasdiqlash uchun «✅ Tasdiqlash» tugmasini bosing 👇"

ORDER_CREATED = (
    "🎉 Buyurtmangiz qabul qilindi!\n\n"
    "🆔 Buyurtma raqami: <b>#{order_id}</b>\n"
    "📊 Holati: ⏳ Kutilmoqda\n\n"
    "Yaqin atrofdagi do'konchi buyurtmani qabul qilganda sizga xabar keladi."
)
ORDER_CANCELLED_DRAFT = "❌ Buyurtma bekor qilindi. Savat tozalandi."

# ---------- mening buyurtmalarim ----------

NO_ORDERS = "Sizda hali buyurtmalar yo'q. «🛒 Buyurtma berish» tugmasini bosing."
MY_ORDERS_TITLE = "📦 <b>Oxirgi buyurtmalaringiz:</b>"
ORDER_CARD = (
    "🆔 <b>#{order_id}</b> · {date}\n📊 {status}\n\n{items}\n💰 Taxminiy jami: <b>{total}</b>"
)
ORDER_ITEM_LINE = "• {product} — {qty} {unit}"
ORDER_CANCEL_DONE = "\n\n❌ <b>Bekor qilindi</b>"
ORDER_CANCEL_TOO_LATE = (
    "Bu buyurtmani endi bekor qilib bo'lmaydi: u allaqachon qabul qilingan yoki bekor qilingan."
)

# ---------- do'konchi ----------

INCOMING_EMPTY = "📭 Do'koningizdan {radius} km radiusda hozircha yangi buyurtma yo'q."
INCOMING_TITLE = (
    "📋 <b>{radius} km radiusdagi yangi buyurtmalar</b>\n"
    "Eng yaqinidan boshlab {count} tasi ko'rsatilmoqda 👇"
)
INCOMING_CARD = (
    "🆔 <b>#{order_id}</b> · 📍 {distance} km\n👤 {customer}\n\n{items}\n"
    "💰 Taxminiy jami: <b>{total}</b>"
)
ACCEPTED_BY_YOU = "\n\n✅ <b>Siz qabul qildingiz</b>\n📱 Xaridor telefoni: {phone}"
ORDER_ALREADY_TAKEN = "Bu buyurtmani boshqa do'konchi qabul qilib bo'ldi yoki u bekor qilingan."
ORDER_OUT_OF_RANGE = "Bu buyurtma sizning hududingizdan tashqarida."
SHOP_ONLY = "Bu bo'lim faqat tasdiqlangan do'konchilar uchun."

CUSTOMER_ORDER_ACCEPTED = (
    "🤝 <b>#{order_id}</b> raqamli buyurtmangizni «{shop_name}» do'koni qabul qildi!\n\n"
    "💡 Do'kon ustamasi: {markup}%. Yakuniy narx bozordagi haqiqiy narx bilan, "
    "mahsulotlar do'konga kelganda aniq bo'ladi.\n"
    "📱 Do'kon telefoni: {shop_phone}"
)

SHOPPING_LIST_EMPTY = (
    "🧾 Hali qabul qilingan buyurtmalar yo'q.\n"
    "Avval «📋 Yangi buyurtmalar» bo'limidan buyurtma qabul qiling."
)
SHOPPING_LIST_TITLE = "🧾 <b>BOZOR RO'YXATI</b>\nQabul qilingan buyurtmalar: {orders} ta\n"
SHOPPING_LIST_LINE = "\n{n}. <b>{product}</b> — {qty} {unit} — {total}\n    👥 {buyers}"
SHOPPING_LIST_TOTAL = "\n\n💰 <b>JAMI BUDJET: {total}</b>"

# ---------- admin ----------

ADMIN_NEW_SHOP = (
    "🆕 <b>Yangi do'konchi so'rovi</b>\n\n"
    "🏪 Do'kon: <b>{shop_name}</b>\n"
    "👤 Egasi: {full_name}\n"
    "📱 Telefon: {phone}\n"
    "🆔 ID: <code>{user_id}</code>"
)
ADMIN_DECISION_APPROVED = "\n\n✅ <b>Tasdiqlandi</b>"
ADMIN_DECISION_REJECTED = "\n\n🚫 <b>Rad etildi</b>"
ADMIN_ALREADY_DECIDED = "Bu so'rov allaqachon ko'rib chiqilgan."

STATS = (
    "📊 <b>Statistika</b>\n\n"
    "👥 Jami foydalanuvchilar: <b>{total}</b>\n"
    "🏠 Aholi: <b>{customers}</b>\n"
    "🏪 Faol do'konlar: <b>{shops}</b>\n"
    "⏳ Tasdiq kutayotgan do'konlar: <b>{pending}</b>"
)


# ---------- buyurtma hayot sikli ----------

UNRELIABLE_CUSTOMER = "\n⚠️ Bu xaridor {count} marta buyurtmani olib ketmagan"

SHOP_ORDERS_EMPTY = "📦 Hozir ishlov berilayotgan buyurtmalar yo'q."
SHOP_ORDERS_TITLE = "📦 <b>Qabul qilingan buyurtmalaringiz:</b> {count} ta"
SHOP_ORDER_CARD = (
    "🆔 <b>#{order_id}</b> · {status}\n"
    "👤 {customer} · 📱 {phone}{warning}\n\n"
    "{items}\n"
    "💰 {total_label}: <b>{total}</b>{deposit}"
)
TOTAL_ESTIMATE_LABEL = "Taxminiy jami (ustama bilan)"
TOTAL_FINAL_LABEL = "Yakuniy jami"
DEPOSIT_WAITING = "\n💵 Avans: {amount} — <i>kutilmoqda</i>"
DEPOSIT_RECEIVED = "\n💵 Avans: {amount} — olingan ✅"
AWAITING_DEPOSIT_NOTE = (
    "\n\n⏳ Yana {count} ta buyurtma avans kutmoqda, ular ro'yxatga kiritilmadi."
)

DEPOSIT_REQUESTED_SHOP = "💵 #{order_id} uchun {amount} avans so'raldi. Xaridorga xabar yuborildi."
DEPOSIT_REQUESTED_CUSTOMER = (
    "💵 «{shop_name}» do'koni <b>#{order_id}</b> buyurtmangiz uchun "
    "<b>{amount}</b> avans so'radi.\n\n"
    "Avansni do'konchiga naqd yoki karta orqali to'lang. To'lov qabul qilingach, "
    "do'konchi mahsulotlarni bozordan olib keladi.\n"
    "📱 Do'kon telefoni: {shop_phone}"
)
DEPOSIT_PAID_SHOP = "✅ #{order_id} uchun avans olindi deb belgilandi."
DEPOSIT_PAID_CUSTOMER = (
    "✅ <b>#{order_id}</b> buyurtmangiz uchun avansingiz qabul qilindi. "
    "Do'konchi mahsulotlarni bozordan olib keladi."
)
ACTION_NOT_AVAILABLE = "Bu amalni endi bajarib bo'lmaydi: buyurtma holati o'zgargan."

ARRIVAL_ASK_PRICE = (
    "🧾 <b>#{order_id}</b> · mahsulot {n}/{count}\n\n"
    "<b>{product}</b> — {qty} {unit}\n"
    "Taxminiy narx: 1 {unit} = {estimate}\n\n"
    "1 {unit} uchun bozordagi <b>haqiqiy narxni</b> yozing yoki pastdagi tugmani bosing 👇"
)
ARRIVAL_SUMMARY_LINE = "• {product} — {qty} {unit} × {price} = {total}"
ARRIVAL_SUMMARY_NOT_FOUND = "• {product} — 🔍 topilmadi"
ARRIVAL_SUMMARY = (
    "🧾 <b>#{order_id} — yakuniy hisob</b>\n\n"
    "{lines}\n\n"
    "Bozordagi narx: {actual}\n"
    "Ustama {markup}%: +{markup_amount}\n"
    "💰 <b>Jami: {final}</b>{deposit}\n"
    "👉 Xaridor to'laydi: <b>{to_pay}</b>{refund}\n\n"
    "To'g'ri bo'lsa, «📦 Do'konga keldi» tugmasini bosing — xaridorga xabar boradi."
)
ARRIVAL_DEPOSIT_LINE = "\nAvans (olingan): −{amount}"
ARRIVAL_DONE_SHOP = "✅ #{order_id} do'konga keldi deb belgilandi. Xaridorga xabar yuborildi."
ARRIVAL_NOTHING_FOUND_SHOP = (
    "🔍 #{order_id}: hech bir mahsulot topilmadi. Buyurtma yopildi, xaridorga xabar yuborildi."
)
ARRIVAL_CANCELLED = "❌ Bekor qilindi. Buyurtma o'zgarishsiz qoldi."

CUSTOMER_ORDER_READY = (
    "📦 <b>#{order_id}</b> buyurtmangiz do'konda! Olib ketishingiz mumkin.\n\n"
    "{lines}\n\n"
    "💰 Jami (ustama bilan): <b>{final}</b>{deposit}\n"
    "👉 To'lanadi: <b>{to_pay}</b>{refund}\n\n"
    "🏪 {shop_name} · 📱 {shop_phone}"
)
CUSTOMER_NOTHING_FOUND = (
    "😔 Afsuski, <b>#{order_id}</b> buyurtmangizdagi mahsulotlar bozorda topilmadi.\n"
    "Avans to'lagan bo'lsangiz, uni qaytarish uchun do'konchi bilan bog'laning: {shop_phone}"
)
CUSTOMER_ORDER_DELIVERED = (
    "✅ <b>#{order_id}</b> buyurtmangiz topshirildi. Xaridingiz uchun rahmat!"
)
CUSTOMER_NOT_PICKED = (
    "⚠️ <b>#{order_id}</b> buyurtmangizni olib ketmadingiz deb belgilandi.\n"
    "Buyurtmalarni o'z vaqtida olib keting — aks holda keyingi safar do'konchilar avans so'raydi."
)
COMPLETED_DELIVERED = "\n\n✔️ <b>Topshirildi</b>"
COMPLETED_NOT_PICKED = "\n\n⚠️ <b>Olib ketilmadi</b>"

ORDER_FINAL_LINE = "\n💳 Yakuniy jami: <b>{final}</b> · to'lanadi: <b>{to_pay}</b>"
REFUND_LINE = "\n↩️ Avansdan qaytariladi: <b>{amount}</b>"


# ---------- manzilni yangilash ----------

ASK_NEW_LOCATION = (
    "📍 Yangi {place} joylashuvini yuboring.\n\n"
    "⚠️ Bu tugma faqat telefondagi Telegram'da ishlaydi."
)
NEW_LOCATION_USE_BUTTON = "Iltimos, pastdagi «📍 Joylashuvni yuborish» tugmasini bosing 👇"
LOCATION_UPDATED_CUSTOMER = (
    "✅ Uy manzilingiz yangilandi.\n"
    "Yangi buyurtmalar shu manzilga bog'lanadi, avval berilganlari o'zgarmaydi."
)
LOCATION_UPDATED_SHOP = (
    "✅ Do'kon manzili yangilandi.\n"
    "Endi buyurtmalar shu nuqtadan {radius} km radiusda qidiriladi."
)

# ---------- do'kon sozlamalari ----------

SHOP_SETTINGS = (
    "⚙️ <b>Do'kon sozlamalari</b>\n\n"
    "📍 Buyurtmalar radiusi: <b>{radius} km</b>\n"
    "💹 Ustama: <b>{markup}%</b>\n"
    "💳 Avans kartasi: {card}\n\n"
    "1-qator — radius, 2-qator — ustama. Kerakli qiymatni bosing 👇\n"
    "<i>Ustama faqat bundan keyin qabul qilinadigan buyurtmalarga qo'llanadi.</i>"
)
SETTING_SAVED = "✅ Saqlandi"
CARD_NOT_SET = "<i>kiritilmagan</i>"
CARD_SHORT = "<b>{masked}</b> ({holder})"

# ---------- "Bozorga boraman" e'loni ----------

ANNOUNCE_PREVIEW = (
    "📢 <b>Bozorga borishingiz haqida e'lon</b>\n\n"
    "Do'koningizdan {radius} km radiusdagi <b>{count}</b> nafar aholiga quyidagi xabar boradi:\n\n"
    "<i>{text}</i>\n\n"
    "Yuborilsinmi?"
)
ANNOUNCE_NO_CUSTOMERS = (
    "📭 Do'koningizdan {radius} km radiusda hali ro'yxatdan o'tgan aholi yo'q.\n"
    "«⚙️ Sozlamalar» bo'limida radiusni kattalashtirib ko'ring."
)
ANNOUNCE_TO_CUSTOMER = (
    "📢 «{shop_name}» do'koni yaqinda shahar bozoriga boradi!\n\n"
    "Shahardan biror narsa kerak bo'lsa, hoziroq «🛒 Buyurtma berish» tugmasi orqali "
    "buyurtma bering — do'konchi uni ham olib keladi."
)
ANNOUNCE_TOO_SOON = (
    "E'lonni {hours} soatda bir marta yuborish mumkin. Keyinroq qayta urinib ko'ring."
)
ANNOUNCE_SENDING = "\n\n⏳ <b>Yuborilmoqda...</b>"
ANNOUNCE_CANCELLED = "\n\n❌ <b>Yuborilmadi</b>"
ANNOUNCE_DONE = "📢 E'lon yuborildi: {sent} nafar aholiga yetib bordi{failed}."
ANNOUNCE_FAILED_PART = ", {count} nafariga yetib bormadi (botni o'chirib qo'yishgan)"



# ---------- texnik xizmat ----------

CUSTOMER_ORDER_EXPIRED = (
    "⌛ <b>#{order_id}</b> buyurtmangizni {days} kun ichida hech bir do'kon qabul qilmadi, "
    "shuning uchun u yopildi.\n"
    "Kerak bo'lsa, «🛒 Buyurtma berish» orqali qaytadan buyurtma bering."
)


# ---------- avans kartasi ----------

ASK_CARD_NUMBER = (
    "💳 Avans qabul qiladigan kartangiz raqamini yozing (16 ta raqam):\n"
    "<i>Masalan: 8600 1234 5678 9012</i>\n\n"
    "Bu raqam faqat siz avans so'ragan xaridorga ko'rsatiladi."
)
CARD_NUMBER_INVALID = "Karta raqami 16 ta raqamdan iborat bo'lishi kerak. Qaytadan yozing:"
ASK_CARD_HOLDER = (
    "👤 Karta egasining ismini yozing (masalan: <i>Rustam K.</i>).\n"
    "Xaridor pul o'tkazayotganda shu ismni solishtirib ko'radi."
)
CARD_HOLDER_INVALID = "Ism {min} tadan {max} tagacha belgidan iborat bo'lsin. Qaytadan yozing:"
CARD_SAVED = (
    "✅ Karta saqlandi: {masked} ({holder}).\n"
    "Endi avans so'raganingizda xaridorga shu karta ko'rsatiladi."
)
CARD_REMOVED = "🗑 Karta o'chirildi"
DEPOSIT_CARD_LINE = (
    "\n\n💳 Karta: <code>{number}</code> ({holder})\n<i>Raqamni bosing — nusxa olinadi.</i>"
)