from config import STAR_PRICE


def calc_price(stars: int) -> float:
    """Считает стоимость покупки в рублях по количеству звёзд."""
    return round(stars * STAR_PRICE, 2)


def format_price(price: float) -> str:
    """Красиво форматирует цену без лишних нулей после запятой."""
    if price == int(price):
        return f"{int(price)}₽"
    return f"{price:.2f}₽"


def get_user_display(user) -> str:
    """Возвращает @username пользователя или его id, если username не задан."""
    return f"@{user.username}" if user.username else f"id{user.id}"
