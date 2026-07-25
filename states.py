from aiogram.fsm.state import StatesGroup, State


class BuyStars(StatesGroup):
    choosing_recipient = State()        # выбор: себе / другу
    entering_friend_username = State()  # ввод юзернейма друга
    choosing_package = State()          # выбор пакета звёзд / ввод числа
    choosing_payment = State()          # выбор способа оплаты
    final_payment = State()             # экран "оплатить по кнопке ниже"
