from bot.keyboards import BTN_HELP, BTN_REGISTER, shop_settings_keyboard, start_keyboard


def test_start_keyboard_has_buttons():
    texts = [button.text for row in start_keyboard.keyboard for button in row]
    assert texts == [BTN_REGISTER, BTN_HELP]


def test_settings_keyboard_marks_current_values():
    rows = shop_settings_keyboard(radius_km=10, markup_percent=15).inline_keyboard
    radius_texts = [button.text for button in rows[0]]
    markup_texts = [button.text for button in rows[1]]
    assert "✓ 10 km" in radius_texts and "5 km" in radius_texts
    assert "✓ 15%" in markup_texts and "10%" in markup_texts
    assert rows[0][0].callback_data == "set_radius:3"


def test_settings_keyboard_card_buttons():
    without_card = shop_settings_keyboard(10, 10).inline_keyboard[2]
    with_card = shop_settings_keyboard(10, 10, has_card=True).inline_keyboard[2]
    assert [b.callback_data for b in without_card] == ["set_card"]
    assert [b.callback_data for b in with_card] == ["set_card", "clear_card"]