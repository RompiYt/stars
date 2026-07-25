from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from config import MIN_STARS, MAX_STARS
from states import BuyStars
from texts import (
    MAIN_MENU_TEXT,
    RECIPIENT_MENU_TEXT,
    FRIEND_USERNAME_TEXT,
    PAYMENT_METHOD_TEXT,
    FINAL_PAYMENT_TEXT,
    INVALID_AMOUNT_TEXT,
    package_screen_text,
)
from keyboards import (
    main_menu_kb,
    recipient_menu_kb,
    friend_username_kb,
    package_kb,
    payment_method_kb,
    final_payment_kb,
)
from utils import calc_price, get_user_display
from database import upsert_user, create_order

router = Router()


# ---------- Старт ----------

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await upsert_user(message.from_user.id, message.from_user.username)
    await message.answer(MAIN_MENU_TEXT, reply_markup=main_menu_kb())


# ---------- Главное меню -> выбор получателя ----------

@router.callback_query(F.data == "buy_stars")
async def show_recipient_menu(callback: CallbackQuery, state: FSMContext):
    await state.set_state(BuyStars.choosing_recipient)
    await callback.message.edit_text(RECIPIENT_MENU_TEXT, reply_markup=recipient_menu_kb())
    await callback.answer()


@router.callback_query(F.data == "back_main")
async def back_to_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(MAIN_MENU_TEXT, reply_markup=main_menu_kb())
    await callback.answer()


# ---------- Купить себе ----------

@router.callback_query(F.data == "recipient_self")
async def recipient_self(callback: CallbackQuery, state: FSMContext):
    username = get_user_display(callback.from_user)
    await state.update_data(recipient_type="self", recipient_username=username)
    await state.set_state(BuyStars.choosing_package)
    await callback.message.edit_text(package_screen_text(username), reply_markup=package_kb())
    await callback.answer()


# ---------- Купить другу ----------

@router.callback_query(F.data == "recipient_friend")
async def recipient_friend(callback: CallbackQuery, state: FSMContext):
    await state.set_state(BuyStars.entering_friend_username)
    await callback.message.edit_text(FRIEND_USERNAME_TEXT, reply_markup=friend_username_kb())
    await callback.answer()


@router.callback_query(F.data == "back_to_recipient")
async def back_to_recipient(callback: CallbackQuery, state: FSMContext):
    await state.set_state(BuyStars.choosing_recipient)
    await callback.message.edit_text(RECIPIENT_MENU_TEXT, reply_markup=recipient_menu_kb())
    await callback.answer()


@router.message(BuyStars.entering_friend_username)
async def friend_username_entered(message: Message, state: FSMContext):
    username = (message.text or "").strip()
    if not username:
        await message.answer(FRIEND_USERNAME_TEXT, reply_markup=friend_username_kb())
        return

    if not username.startswith("@"):
        username = "@" + username

    await state.update_data(recipient_type="friend", recipient_username=username)
    await state.set_state(BuyStars.choosing_package)
    await message.answer(package_screen_text(username), reply_markup=package_kb())


# ---------- Выбор пакета звёзд ----------

@router.callback_query(F.data == "back_package")
async def back_from_package(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if data.get("recipient_type") == "friend":
        await state.set_state(BuyStars.entering_friend_username)
        await callback.message.edit_text(FRIEND_USERNAME_TEXT, reply_markup=friend_username_kb())
    else:
        await state.set_state(BuyStars.choosing_recipient)
        await callback.message.edit_text(RECIPIENT_MENU_TEXT, reply_markup=recipient_menu_kb())
    await callback.answer()


@router.callback_query(F.data.startswith("package_"))
async def package_chosen(callback: CallbackQuery, state: FSMContext):
    stars = int(callback.data.split("_", 1)[1])
    price = calc_price(stars)
    await state.update_data(stars=stars, price=price)
    await state.set_state(BuyStars.choosing_payment)
    await callback.message.edit_text(PAYMENT_METHOD_TEXT, reply_markup=payment_method_kb())
    await callback.answer()


@router.message(BuyStars.choosing_package)
async def custom_amount_entered(message: Message, state: FSMContext):
    text = (message.text or "").strip().replace(" ", "")
    if not text.isdigit():
        await message.answer(INVALID_AMOUNT_TEXT)
        return

    stars = int(text)
    if stars < MIN_STARS or stars > MAX_STARS:
        await message.answer(INVALID_AMOUNT_TEXT)
        return

    price = calc_price(stars)
    await state.update_data(stars=stars, price=price)
    await state.set_state(BuyStars.choosing_payment)
    await message.answer(PAYMENT_METHOD_TEXT, reply_markup=payment_method_kb())


# ---------- Способ оплаты ----------

@router.callback_query(F.data == "back_to_package")
async def back_to_package(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    username = data.get("recipient_username", "")
    await state.set_state(BuyStars.choosing_package)
    await callback.message.edit_text(package_screen_text(username), reply_markup=package_kb())
    await callback.answer()


@router.callback_query(F.data == "payment_sbp")
async def payment_sbp(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await state.set_state(BuyStars.final_payment)

    # создаём заявку в БД со статусом "pending" — реальная оплата подключится позже
    await create_order(
        user_id=callback.from_user.id,
        recipient_username=data.get("recipient_username", ""),
        stars_amount=data.get("stars", 0),
        price=data.get("price", 0),
        payment_method="sbp",
    )

    await callback.message.edit_text(FINAL_PAYMENT_TEXT, reply_markup=final_payment_kb())
    await callback.answer()


# ---------- Финальный экран оплаты ----------

@router.callback_query(F.data == "back_to_payment_method")
async def back_to_payment_method(callback: CallbackQuery, state: FSMContext):
    await state.set_state(BuyStars.choosing_payment)
    await callback.message.edit_text(PAYMENT_METHOD_TEXT, reply_markup=payment_method_kb())
    await callback.answer()


@router.callback_query(F.data == "pay_now")
async def pay_now(callback: CallbackQuery, state: FSMContext):
    # заглушка — сюда позже подключим создание платежа в ЮKassa (СБП)
    await callback.answer("Оплата в разработке 🛠", show_alert=True)
