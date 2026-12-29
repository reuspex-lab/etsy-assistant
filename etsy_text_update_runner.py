import json
import os
import requests
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY")
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET")
SHOP_NAME = os.getenv("SHOP_NAME")

TOKEN_FILE = Path("etsy_token.json")
AI_RESULTS_FILE = Path("etsy_ai_results.csv")

BASE_URL = "https://openapi.etsy.com/v3/application"


def load_token():
    if not TOKEN_FILE.exists():
        print("Нет etsy_token.json. Нужна авторизация Etsy.")
        return None

    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def update_listing_text(listing_id, title=None, description=None):
    token = load_token()

    if not token:
        return False

    url = f"{BASE_URL}/shops/{SHOP_NAME}/listings/{listing_id}"

    headers = {
        "Authorization": f"Bearer {token['access_token']}",
        "x-api-key": ETSY_API_KEY,
        "Content-Type": "application/x-www-form-urlencoded",
    }

    data = {}

    if title:
        data["title"] = title

    if description:
        data["description"] = description

    if not data:
        print(f"Нет данных для обновления listing {listing_id}")
        return False

    response = requests.patch(url, headers=headers, data=data)

    print(f"Listing {listing_id}")
    print(response.status_code)
    print(response.text)

    return response.status_code in [200, 201]


def main():
    print("=== ETSY TEXT UPDATE RUNNER ===")
    print("Модуль готов к обновлению title/description через Etsy API.")
    print("Пока ждёт действующий etsy_token.json.")


if __name__ == "__main__":
    main()