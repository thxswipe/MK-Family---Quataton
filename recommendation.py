from database import db


class RecommendationEngine:

    def __init__(self):
        self.db = db

    # =====================================
    # НОРМАЛИЗАЦИЯ НАЗВАНИЙ
    # =====================================

    def normalize(self, text):

        return str(text).strip().lower()

    # =====================================
    # ПОИСК РЕСТОРАНОВ
    # =====================================

    def find_restaurants(self, cuisine=None):

        restaurants = self.db.get_restaurants()

        if not cuisine:
            return restaurants

        cuisine = self.normalize(cuisine)

        keywords = {

            "азиатская": [
                "wok point",
                "afsona family"
            ],

            "паназиатская": [
                "wok point"
            ],

            "турецкая": [
                "taksim fast food",
                "nan cakes&bakes"
            ],

            "казахская": [
                "sarqyt"
            ],

            "узбекская": [
                "afsona"
            ],

            "европейская": [
                "nan cakes&bakes",
                "traveler's coffee"
            ],

            "кофейня": [
                "traveler's coffee"
            ],

            "семейная": [
                "afsona family"
            ],

            "халал": [
                "friday"
            ],

            "восточная": [
                "afsona",
                "afsona family"
            ]
        }

        selected = keywords.get(cuisine)

        if selected is None:

            selected = [cuisine]

        result = []

        for restaurant in restaurants:

            name = self.normalize(
                restaurant.get("name", "")
            )

            restaurant_cuisine = self.normalize(
                restaurant.get("cuisine", "")
            )

            if any(
                keyword in name or keyword in restaurant_cuisine
                for keyword in selected
            ):

                result.append(restaurant)

        return result

    # =====================================
    # ПОИСК БЛЮД
    # =====================================

    def recommend_dishes(
        self,
        budget,
        people=1,
        restaurant=None,
        spicy=None
    ):

        if budget <= 0 or people < 1:
            return []

        dishes = self.db.get_dishes_by_budget(
            budget=budget,
            restaurant=restaurant
        )

        result = []

        for dish in dishes:

            price = dish.get("price_kzt")

            if price is None:
                continue

            try:
                price = float(price)
            except (ValueError, TypeError):
                continue

            if price <= 0:
                continue

            # Фильтрация по остроте
            if spicy is False:

                if dish.get("spiciness") != "неострое":
                    continue

            elif spicy is True:

                if dish.get("spiciness") != "острое":
                    continue

            result.append(dish)

        return result

    # =====================================
    # СОЗДАНИЕ НАБОРА
    # =====================================

    def create_set(
        self,
        budget,
        people=1,
        restaurant=None,
        spicy=None
    ):

        if budget <= 0:

            return {
                "items": [],
                "total": 0,
                "message": "Укажите положительный бюджет."
            }

        if people < 1:

            return {
                "items": [],
                "total": 0,
                "message": "Количество гостей должно быть больше нуля."
            }

        dishes = self.recommend_dishes(
            budget=budget,
            people=people,
            restaurant=restaurant,
            spicy=spicy
        )

        if not dishes:

            return {
                "items": [],
                "total": 0,
                "message": "Подходящих блюд не найдено."
            }

        # Убираем дубликаты по ID
        unique_dishes = {}

        for dish in dishes:

            unique_dishes[dish["id"]] = dish

        dishes = list(unique_dishes.values())

        # Сначала рассматриваем более дорогие блюда
        dishes.sort(
            key=lambda x: float(x["price_kzt"]),
            reverse=True
        )

        # Максимальное количество разных позиций
        max_items = min(
            len(dishes),
            max(people * 2, 1)
        )

        # Динамическое программирование:
        # ищем набор с максимальной суммой
        # в пределах бюджета.

        states = {
            0: []
        }

        for dish in dishes:

            price = int(float(dish["price_kzt"]))

            new_states = dict(states)

            for total, selected in states.items():

                new_total = total + price

                if new_total > budget:
                    continue

                if len(selected) >= max_items:
                    continue

                if new_total not in new_states:

                    new_states[new_total] = (
                        selected + [dish]
                    )

            states = new_states

        best_total = max(states.keys())

        selected = states[best_total]

        return {

            "items": selected,

            "total": best_total,

            "budget": budget,

            "people": people,

            "remaining": budget - best_total,

            "message": "Набор успешно подобран."

        }

    # =====================================
    # ИНФОРМАЦИЯ О РЕСТОРАНЕ
    # =====================================

    def get_restaurant(self, restaurant):

        return self.db.get_restaurant_info(
            restaurant
        )

    # =====================================
    # ФОРМИРОВАНИЕ ТЕКСТА РЕКОМЕНДАЦИИ
    # =====================================

    def format_recommendation(self, result):

        if not result["items"]:

            return result["message"]

        lines = []

        lines.append("Предлагаю следующий набор:\n")

        for dish in result["items"]:

            lines.append(
                f"• {dish['name']} — "
                f"{dish['price_kzt']} ₸"
            )

        lines.append(
            f"\nИтого: {result['total']} ₸"
        )

        lines.append(
            f"Бюджет: {result['budget']} ₸"
        )

        lines.append(
            f"Остаток: {result['remaining']} ₸"
        )

        lines.append(
            "\nКоличество гостей: "
            f"{result['people']}"
        )

        lines.append(
            "\nОкончательный состав и стоимость "
            "подтверждает оператор."
        )

        return "\n".join(lines)


# =========================================
# СОЗДАНИЕ ОБЪЕКТА
# =========================================

engine = RecommendationEngine()


# =========================================
# ТЕСТИРОВАНИЕ
# =========================================

if __name__ == "__main__":

    print("\n" + "=" * 50)

    print("MK FAMILY — СИСТЕМА РЕКОМЕНДАЦИЙ")

    print("=" * 50)

    # Тест 1. Поиск ресторанов

    print("\nТЕСТ 1: Азиатская кухня")

    restaurants = engine.find_restaurants(
        "азиатская"
    )

    for restaurant in restaurants:

        print(
            restaurant["name"],
            "-",
            restaurant["cuisine"]
        )

    # Тест 2. Подбор блюд

    print("\nТЕСТ 2: Набор до 7000 ₸")

    result = engine.create_set(

        budget=7000,

        people=2,

        restaurant="Wok Point",

        spicy=False

    )

    print(
        engine.format_recommendation(result)
    )

    # Тест 3. Казахская кухня

    print("\nТЕСТ 3: Казахская кухня")

    restaurants = engine.find_restaurants(
        "казахская"
    )

    for restaurant in restaurants:

        print(
            restaurant["name"],
            "-",
            restaurant["address"]
        )

    # Тест 4. Проверка бюджета

    print("\nТЕСТ 4: Проверка бюджета")

    result = engine.create_set(

        budget=5000,

        people=3,

        restaurant=None,

        spicy=None

    )

    print(
        engine.format_recommendation(result)
    )

    print("\n" + "=" * 50)

    print("ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")