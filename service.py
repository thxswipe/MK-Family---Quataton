from datetime import datetime, timedelta
from database import db


class ServiceManager:

    def __init__(self):
        self.delivery_info = db.get_delivery_info()

    # Получение числового значения из базы
    def get_number(self, key, default=0):
        value = self.delivery_info.get(key, default)

        try:
            return int(float(str(value).replace("₸", "").strip()))
        except (ValueError, TypeError):
            return default

    # Проверка, работает ли ресторан в указанное время
    def is_restaurant_open(self, restaurant, requested_time=None):
        restaurants = db.get_restaurants()

        matches = [
            r for r in restaurants
            if str(r.get("name", "")).lower() == restaurant.lower()
        ]

        if not matches:
            return False

        now = requested_time or datetime.now()

        for r in matches:
            opening = str(r.get("opens", "00:00"))
            closing = str(r.get("closes", "23:59"))

            try:
                open_hour, open_minute = map(int, opening.split(":"))
                close_hour, close_minute = map(int, closing.split(":"))

                current_minutes = now.hour * 60 + now.minute
                opening_minutes = open_hour * 60 + open_minute
                closing_minutes = close_hour * 60 + close_minute

                # Работа через полночь
                if closing_minutes <= opening_minutes:
                    if current_minutes >= opening_minutes:
                        return True

                    if current_minutes < closing_minutes:
                        return True

                else:
                    if opening_minutes <= current_minutes < closing_minutes:
                        return True

            except (ValueError, TypeError):
                continue

        return False

    # Проверка времени доставки
    def is_delivery_available(self, requested_time=None):
        now = requested_time or datetime.now()

        start = self.delivery_info.get("opens", "10:00")
        end = self.delivery_info.get("closes", "24:00")

        try:
            start_hour, start_minute = map(int, str(start).split(":"))

            if str(end) == "24:00":
                end_hour, end_minute = 24, 0
            else:
                end_hour, end_minute = map(int, str(end).split(":"))

            current_minutes = now.hour * 60 + now.minute

            return (
                start_hour * 60 + start_minute
                <= current_minutes
                < end_hour * 60 + end_minute
            )

        except (ValueError, TypeError):
            return False

    # Расчёт стоимости доставки
    def calculate_delivery(self, total, zone="city"):
        courier_from = self.get_number("courier_from_kzt", 600)
        free_city = self.get_number("free_from_city_kzt", 7000)
        free_suburb = self.get_number("free_from_suburb_kzt", 15000)

        if zone == "suburb":
            if total >= free_suburb:
                return {
                    "free": True,
                    "message": "Доставка бесплатная.",
                    "courier_from": courier_from
                }

            return {
                "free": False,
                "message": (
                    f"Для бесплатной доставки за город "
                    f"нужно набрать заказ на {free_suburb} ₸."
                ),
                "courier_from": courier_from
            }

        if total >= free_city:
            return {
                "free": True,
                "message": "Доставка бесплатная.",
                "courier_from": courier_from
            }

        return {
            "free": False,
            "message": (
                f"Для бесплатной доставки по городу "
                f"нужно набрать заказ на {free_city} ₸."
            ),
            "courier_from": courier_from
        }

    # Минимальное время приготовления и доставки
    def get_minimum_delivery_time(self):
        return self.get_number("min_minutes", 60)

    # ======================================
    # ПРОВЕРКА ВРЕМЕНИ ЗАКАЗА
    # ======================================

    def validate_order_time(
        self,
        time_text,
        restaurant,
        method="delivery"
    ):

        now = datetime.now()

        # Получаем минимальное время ожидания
        minimum_minutes = self.get_minimum_delivery_time()

        earliest_time = now + timedelta(
            minutes=minimum_minutes
        )

        # Округляем до следующей минуты
        earliest_time = earliest_time.replace(
            second=0,
            microsecond=0
        )

        # Проверяем формат времени
        try:

            requested_clock = datetime.strptime(
                time_text.strip(),
                "%H:%M"
            ).time()

        except ValueError:

            return {
                "valid": False,
                "error": "format",
                "message": (
                    "Напишите время в формате ЧЧ:ММ, "
                    "например 19:00."
                )
            }

        # Создаём дату с указанным временем
        requested_time = now.replace(
            hour=requested_clock.hour,
            minute=requested_clock.minute,
            second=0,
            microsecond=0
        )

        # Проверяем минимальное время
        if requested_time < earliest_time:

            return {
                "valid": False,
                "error": "too_soon",
                "earliest": earliest_time.strftime("%H:%M"),
                "message": (
                    f"К сожалению, к этому времени "
                    f"заказ не успеет приготовиться. "
                    f"Ближайшее время — "
                    f"{earliest_time.strftime('%H:%M')}."
                )
            }

        # Проверяем часы ресторана
        if not self.is_restaurant_open(
            restaurant,
            requested_time
        ):

            return {
                "valid": False,
                "error": "restaurant_closed",
                "message": (
                    f"{restaurant} не работает "
                    f"в указанное время."
                )
            }

        # Проверяем часы доставки
        if method == "delivery":

            if not self.is_delivery_available(
                requested_time
            ):

                return {
                    "valid": False,
                    "error": "delivery_closed",
                    "message": (
                        "В указанное время доставка "
                        "не работает."
                    )
                }

        return {
            "valid": True,
            "requested_time": requested_time.strftime("%H:%M"),
            "message": "Время доступно."
        }

    # Предложение дополнительных блюд
    def get_upsell(self, restaurant, current_total, budget, limit=3):
        remaining = budget - current_total

        if remaining <= 0:
            return []

        dishes = db.get_dishes_by_budget(
            budget=remaining,
            restaurant=restaurant
        )

        suggestions = []

        for dish in dishes:
            name = str(dish.get("name", "")).strip()
            price = dish.get("price_kzt", 0)

            if not name:
                continue

            try:
                price = float(price)
            except (ValueError, TypeError):
                continue

            if price <= 0:
                continue

            suggestions.append({
                "name": name,
                "price": price
            })

            if len(suggestions) >= limit:
                break

        return suggestions

    # Формирование информации о доставке
    def get_delivery_summary(self, total, zone="city"):
        delivery = self.calculate_delivery(total, zone)
        minimum_time = self.get_minimum_delivery_time()

        if delivery["free"]:
            delivery_text = "Доставка бесплатная."
        else:
            delivery_text = (
                f"Стоимость доставки начинается от "
                f"{delivery['courier_from']} ₸. "
                f"Точную стоимость уточнит оператор."
            )

        return (
            f"{delivery_text}\n"
            f"Минимальное время ожидания — {minimum_time} минут."
        )


# Создание объекта сервиса
service = ServiceManager()


# Проверка работы модуля
if __name__ == "__main__":

    print("\n=== ТЕСТ ЛОГИКИ ДОСТАВКИ ===\n")

    print("Доставка на 5000 ₸:")
    print(service.get_delivery_summary(5000))

    print("\nДоставка на 8000 ₸:")
    print(service.get_delivery_summary(8000))

    print("\nДоставка за город на 10000 ₸:")
    print(service.get_delivery_summary(10000, "suburb"))

    print("\nМинимальное время:")
    print(service.get_minimum_delivery_time(), "минут")

    print("\nПроверка ресторанов:")

    for restaurant in db.get_restaurants():
        name = restaurant.get("name")

        print(
            name,
            "—",
            "Открыт" if service.is_restaurant_open(name) else "Закрыт"
        )

    print("\n=== ТЕСТ ЗАВЕРШЁН ===")