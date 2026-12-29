import pandas as pd
import os


# Путь к базе данных
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_PATH = os.path.join(
    BASE_DIR,
    "data",
    "MK_Family_menu_database.xlsx"
)


class MenuDatabase:

    def __init__(self):

        if not os.path.exists(DATABASE_PATH):
            raise FileNotFoundError(
                f"База данных не найдена: {DATABASE_PATH}"
            )

        # Загружаем все листы Excel
        self.menu = pd.read_excel(
            DATABASE_PATH,
            sheet_name="menu"
        )

        self.restaurants = pd.read_excel(
            DATABASE_PATH,
            sheet_name="restaurants"
        )

        self.delivery = pd.read_excel(
            DATABASE_PATH,
            sheet_name="delivery"
        )

        self.notes = pd.read_excel(
            DATABASE_PATH,
            sheet_name="notes"
        )

        # Убираем возможные пропуски
        self.menu["name"] = self.menu["name"].fillna("")
        self.menu["restaurant"] = self.menu["restaurant"].fillna("")

        print("База данных успешно загружена!")

    # Получить все рестораны
    def get_restaurants(self):

        return self.restaurants.to_dict(
            orient="records"
        )

    # Найти блюда конкретного ресторана
    def get_restaurant_menu(self, restaurant):

        result = self.menu[
            self.menu["restaurant"].str.lower()
            == restaurant.lower()
        ]

        return result.to_dict(
            orient="records"
        )

    # Поиск блюд по названию
    def search_dishes(self, query):

        query = query.lower()

        result = self.menu[
            self.menu["name"].str.lower().str.contains(
                query,
                na=False,
                regex=False
            )
        ]

        return result.to_dict(
            orient="records"
        )

    # Поиск блюд по бюджету
    def get_dishes_by_budget(
        self,
        budget,
        restaurant=None
    ):

        result = self.menu[
            self.menu["price_kzt"] <= budget
        ]

        if restaurant:

            result = result[
                result["restaurant"].str.lower()
                == restaurant.lower()
            ]

        result = result.sort_values(
            by="price_kzt"
        )

        return result.to_dict(
            orient="records"
        )

    # Поиск острых или неострых блюд
    def get_dishes_by_spiciness(
        self,
        spicy=False
    ):

        spiciness = "острое" if spicy else "неострое"

        result = self.menu[
            self.menu["spiciness"] == spiciness
        ]

        return result.to_dict(
            orient="records"
        )

    # Получить информацию о ресторане
    def get_restaurant_info(self, restaurant):

        result = self.restaurants[
            self.restaurants["name"].str.lower()
            == restaurant.lower()
        ]

        return result.to_dict(
            orient="records"
        )

    # Получить условия доставки
    def get_delivery_info(self):

        return dict(
            zip(
                self.delivery["parameter"],
                self.delivery["value"]
            )
        )


# Создаём объект базы данных
db = MenuDatabase()
