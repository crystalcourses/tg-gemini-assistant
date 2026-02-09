from aiogram.utils.keyboard import InlineKeyboardBuilder


NEW_REQUEST_CB = "new_request"


def new_request_kb():
    kb = InlineKeyboardBuilder()
    kb.button(text="Новый запрос", callback_data=NEW_REQUEST_CB)
    kb.adjust(1)
    return kb.as_markup()
