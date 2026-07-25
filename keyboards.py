from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import PACKAGES
from utils import calc_price, format_price


def main_menu_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="⭐ Купить Stars", callback_data="buy_stars")
    return b.as_markup()


def recipient_menu_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="Купить себе", callback_data="recipient_self")
    b.button(text="Купить другу", callback_data="recipient_friend")
    b.button(text="Назад", callback_data="back_main")
    b.adjust(2, 1)
    return b.as_markup()


def friend_username_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="Назад", callback_data="back_to_recipient")
    return b.as_markup()


def package_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for amount in PACKAGES:
        price = format_price(calc_price(amount))
        b.button(text=f"⭐ {amount} звёзд — {price}", callback_data=f"package_{amount}")
    b.button(text="Назад", callback_data="back_package")
    # 7 пакетов по 2 в ряд + одиночный последний + кнопка назад
    b.adjust(2, 2, 2, 1, 1)
    return b.as_markup()


def payment_method_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="СБП", callback_data="payment_sbp")
    b.button(text="Назад", callback_data="back_to_package")
    b.adjust(1, 1)
    return b.as_markup()


def final_payment_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="Оплатить", callback_data="pay_now")
    b.button(text="Назад", callback_data="back_to_payment_method")
    b.adjust(1, 1)
    return b.as_markup()
