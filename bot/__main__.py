from bot.main import main

try:
    main()
except KeyboardInterrupt:
    # Ctrl+C bosilganda uzun xato matnini chiqarmasdan, jimgina to'xtaydi
    pass