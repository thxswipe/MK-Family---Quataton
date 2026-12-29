import time

from google import genai
from google.genai import types

from config import GEMINI_API_KEY, GEMINI_MODEL

if not GEMINI_API_KEY:
    raise ValueError("Не найден GEMINI_API_KEY в .env")

client = genai.Client(api_key=GEMINI_API_KEY)


def S(type_, description="", **extra):
    return {"type": type_, "description": description, **extra}


def tool(name, description, props=None, required=()):
    return types.FunctionDeclaration(
        name=name,
        description=description,
        parameters_json_schema={
            "type": "object",
            "properties": props or {},
            "required": list(required),
        },
    )


TOOLS = [types.Tool(function_declarations=[
    tool("search_menu",
         "Поиск настоящих блюд в меню. Возвращает id, названия, цены, описания.",
         {"restaurant": S("string", "Точное название ресторана. Пусто = все"),
          "words": S("array", "Слова для поиска (подходит любое), по-русски: "
                     "['рис'], ['чай','айран']", items={"type": "string"}),
          "max_price": S("integer", "Максимальная цена позиции"),
          "not_spicy": S("boolean", "Только неострые"),
          "exclude_ids": S("array", "id, которые не показывать",
                           items={"type": "string"})}),
    tool("set_cart",
         "Заменить всю корзину (один ресторан). Сумму считает код. "
         "Вызывай при любом изменении состава.",
         {"items": S("array", "Все позиции корзины", items={
             "type": "object",
             "properties": {"id": S("string"), "qty": S("integer")},
             "required": ["id", "qty"]}),
          "budget": S("integer", "Бюджет гостя, 0 если не называл")},
         required=["items"]),
    tool("check_time",
         "Проверить, успеем ли к этому времени: минимум 60 минут, часы "
         "ресторана и доставки.",
         {"time": S("string", "ЧЧ:ММ, 'asap' или '+N' (через N минут)"),
          "method": S("string", enum=["delivery", "pickup"]),
          "restaurant": S("string", "Если корзина ещё пуста"),
          "tomorrow": S("boolean", "Гость сказал «завтра»")},
         required=["time"]),
    tool("checkout",
         "Проверить данные заказа и получить итог. Вызывай, когда известны все данные.",
         {"method": S("string", enum=["delivery", "pickup"]),
          "zone": S("string", "Только для доставки", enum=["city", "suburb"]),
          "address": S("string", "Только для доставки"),
          "time": S("string", "ЧЧ:ММ, 'asap' или '+N'"),
          "tomorrow": S("boolean", "Заказ на завтра"),
          "payment": S("string", enum=["cash", "card"])},
         required=["method", "time", "payment"]),
    tool("confirm_order",
         "Передать заказ оператору. Только если гость в новом сообщении ясно "
         "подтвердил показанный итог."),
    tool("cancel_order", "Гость хочет полностью отменить заказ."),
])]


def generate(history, system_prompt):
    """Один запрос к Gemini, с повторами при перегрузке (high demand)."""
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        tools=TOOLS,
        temperature=0.4,
    )
    for attempt in range(3):
        try:
            return client.models.generate_content(
                model=GEMINI_MODEL, contents=history, config=config
            )
        except Exception as error:
            print("Ошибка Gemini:", error)
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))