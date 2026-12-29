import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY", "").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET", "").strip()

SHOP_ID = "17802627"

TOKEN_FILE = "etsy_token.json"

BASE_URL = "https://openapi.etsy.com/v3/application"


def load_token():
    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def get_headers():

    token_data = load_token()

    return {
        "x-api-key": f"{ETSY_API_KEY}:{ETSY_SHARED_SECRET}",
        "Authorization": f"Bearer {token_data['access_token']}",
    }


headers = get_headers()

url = f"{BASE_URL}/shops/{SHOP_ID}/listings/active"

response = requests.get(
    url,
    headers=headers
)

print("=" * 60)
print("STATUS:", response.status_code)
print("=" * 60)
print(response.text)