import os
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()


# Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Модель Gemini
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


# WhatsApp Cloud API
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")

PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")

WHATSAPP_BUSINESS_ACCOUNT_ID = os.getenv(
    "WHATSAPP_BUSINESS_ACCOUNT_ID"
)

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")


# Проверка наличия Gemini API Key
if not GEMINI_API_KEY:
    print("ВНИМАНИЕ: GEMINI_API_KEY не найден в .env")