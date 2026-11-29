# 🏪 Qishloq Do'koni — Smart Pre-Order Bot

Qishloq aholisi va do'kon egasini bog'laydigan Telegram bot. Aholi shahardan kerakli
narsalarni oldindan buyurtma qiladi, do'konchi esa butun qishloq buyurtmalarini **bitta
bozor ro'yxati** va **aniq budjet** ko'rinishida oladi.

> Muallif: **Isakov Abdulaziz**
> Holati: ishlaydi, Railway serverida 24/7 joylashgan

---

## Muammo

Qishloq do'konlarida kerakli mahsulot ko'pincha bo'lmaydi: do'konchi shahar bozoriga
"taxminan" boradi, ba'zi narsalar sotilmay qoladi, ba'zilari yetmaydi. Aholi esa bitta
narsa uchun shaharga borishga majbur bo'ladi — vaqt va yo'l kirasi ketadi.

## Yechim

1. **Aholi** botda buyurtma beradi: mahsulot, miqdor, o'lchov birligi, taxminiy narx.
2. **Do'konchi** o'z radiusidagi (masalan, 10 km) buyurtmalarni ko'radi va qabul qiladi.
3. Bot barcha qabul qilingan buyurtmalarni **bitta bozor ro'yxatiga** yig'adi:
   bir xil mahsulotlar qo'shiladi, har biri kimga tegishli ekani va jami budjet ko'rsatiladi.
4. Do'konchi bozordan qaytgach haqiqiy narxlarni kiritadi — xaridorga yakuniy summa boradi.
5. Xaridor buyurtmasini do'kondan olib ketadi.

---

## Imkoniyatlar

**Xaridor (qishloq aholisi)**
- Telefon raqami va uy joylashuvi bilan ro'yxatdan o'tish
- Savatga bir nechta mahsulot qo'shish (mashhur mahsulotlar tugma ko'rinishida)
- Buyurtmani uy manziliga yoki hozirgi joylashuvga bog'lash
- "Mening buyurtmalarim": holat, yakuniy summa, kutilayotgan buyurtmani bekor qilish
- Har bir bosqichda xabar: qabul qilindi, avans so'raldi, do'konga keldi, topshirildi

**Do'konchi**
- Admin tasdiqlagandan keyin ishlash
- Radius ichidagi yangi buyurtmalar, eng yaqinidan boshlab (Haversine formulasi)
- Buyurtmani qabul qilish — ikki do'konchi bir vaqtda bossa ham faqat bittasiga tushadi
- 🧾 **Bozor ro'yxati** — mahsulotlar jamlangan, jami budjet bilan
- 💵 **Avans** (20% yoki 50%) — karta raqami xaridorga avtomatik ko'rsatiladi
- **Haqiqiy narx** kiritish: har bir mahsulot uchun narx yoki "topilmadi"
- **Ustama** (0–20%) — qabul qilingan paytdagi foiz buyurtmaga muhrlanadi
- ⚠️ **Ishonch reytingi** — buyurtmani olib ketmagan xaridorlar haqida ogohlantirish
- 📢 **"Bozorga boraman"** e'loni radiusdagi aholiga (12 soatda bir marta)
- ⚙️ Sozlamalar: radius, ustama, avans kartasi

**Admin**
- Yangi do'konchilarni tasdiqlash yoki rad etish
- `/stats` — foydalanuvchilar statistikasi

**Ishonchlilik**
- Bot qayta ishga tushsa ham savat va suhbat bosqichi saqlanadi
- 7 kun ichida hech kim qabul qilmagan buyurtma avtomatik yopiladi
- Har kuni bazaning zaxira nusxasi olinadi (oxirgi 7 kunligi saqlanadi)
- Bazaga yangi ustunlar avtomatik qo'shiladi (migratsiya), eski ma'lumotlar saqlanadi
- Sekin internetda uzilib qolmaslik uchun kutish vaqtlari va xatolarga chidamlilik

---

## Texnologiyalar

| Qism | Texnologiya |
|---|---|
| Til | Python 3.11 |
| Telegram | python-telegram-bot 22 (asinxron, ConversationHandler) |
| Ma'lumotlar bazasi | SQLite + aiosqlite (WAL rejimi, tranzaksiyalar) |
| Geolokatsiya | Haversine formulasi + "bounding box" SQL filtri |
| Testlar | pytest, pytest-asyncio |
| Kod sifati | ruff |
| Server | Railway (doimiy disk — Volume) |

---

## Loyiha tuzilmasi

```
qishloq_dokoni/
├── bot/
│   ├── __main__.py          # `python -m bot` kirish nuqtasi
│   ├── main.py              # Application, handlerlar, persistence
│   ├── settings.py          # .env dan sozlamalar
│   ├── constants.py         # rollar, holatlar, chegaralar
│   ├── messages.py          # botning barcha matnlari
│   ├── keyboards.py         # barcha tugmalar
│   ├── maintenance.py       # fon ishlari: eski buyurtmalar, zaxira nusxa
│   ├── callbacks/           # Telegram handlerlari
│   │   ├── registration.py  # ro'yxatdan o'tish
│   │   ├── ordering.py      # buyurtma berish (savat)
│   │   ├── my_orders.py     # xaridor buyurtmalari
│   │   ├── shop.py          # do'konchi: qabul, avans, bozor ro'yxati
│   │   ├── arrival.py       # bozordan qaytish: haqiqiy narxlar
│   │   ├── announce.py      # "Bozorga boraman" e'loni
│   │   ├── shop_settings.py # radius, ustama, karta
│   │   ├── location.py      # manzilni yangilash
│   │   ├── admin.py         # do'konchini tasdiqlash, statistika
│   │   ├── common.py, menus.py
│   ├── services/            # Telegram'dan mustaqil biznes mantiq
│   │   ├── geo.py           # Haversine, radius
│   │   ├── pricing.py       # narx va miqdorni tushunish
│   │   ├── billing.py       # ustama, avans, yakuniy summa
│   │   ├── shopping_list.py # bozor ro'yxatini jamlash
│   │   ├── normalize.py     # mahsulot nomlarini bir xillashtirish
│   │   ├── card.py, backup.py
│   ├── database/
│   │   ├── schema.sql       # jadvallar
│   │   └── db.py            # barcha so'rovlar va migratsiyalar
│   └── utils/               # log, matnni bo'lish, xavfsiz javob
├── tests/                   # 96 ta avtomatik test
├── railway.json             # server uchun ishga tushirish buyrug'i
├── .python-version
├── requirements.txt
└── .env.example
```

Asosiy tamoyil: **biznes mantiq (`services/`) Telegram'dan ajratilgan.** Narx hisoblash,
masofa, bozor ro'yxati kabi funksiyalar oddiy Python funksiyalari bo'lgani uchun ularni
testlar bilan to'liq tekshirish mumkin.

---

## Kompyuterda ishga tushirish

```bash
git clone https://github.com/<username>/qishloq_dokoni.git
cd qishloq_dokoni

python -m venv .venv
source .venv/Scripts/activate      # Windows (Git Bash)
# source .venv/bin/activate        # Linux / macOS

pip install -r requirements.txt
cp .env.example .env               # BOT_TOKEN va ADMIN_IDS ni yozing
python -m bot
```

`.env` sozlamalari:

| O'zgaruvchi | Ma'nosi | Misol |
|---|---|---|
| `BOT_TOKEN` | @BotFather bergan token | `123456:ABC...` |
| `ADMIN_IDS` | Admin Telegram ID lari, vergul bilan | `111111111` |
| `DB_PATH` | Baza fayli | `data/bot.db` |
| `DEFAULT_RADIUS_KM` | Do'konchining boshlang'ich radiusi | `10` |
| `LOG_LEVEL` | Log darajasi | `INFO` |

## Testlar

```bash
python -m pytest
ruff check .
```

---

## Serverga joylash (Railway)

1. Railway → **New Project** → **Deploy from GitHub repo** → shu repo.
2. **Variables**: `BOT_TOKEN`, `ADMIN_IDS`, `DB_PATH=/data/bot.db`, `DEFAULT_RADIUS_KM`, `LOG_LEVEL`.
3. **Volume** qo'shing, mount path: `/data` — baza, zaxira nusxalar va suhbat holati shu yerda saqlanadi.
4. **Deploy**. Ishga tushirish buyrug'i `railway.json` da: `python -m bot`.

Keyingi yangilanishlar: `git push` — Railway yangi versiyani o'zi ishga tushiradi.

> ⚠️ Bitta token bilan bot faqat bir joyda ishlay oladi. Kompyuterda sinash uchun
> alohida **sinov boti** tokenidan foydalaning.

---

## Kelajakdagi rejalar

- Click / Payme orqali avansni bot ichida to'lash
- Admin uchun veb boshqaruv paneli
- Bir nechta qishloq va do'konlar bo'yicha statistika
- Rus tili