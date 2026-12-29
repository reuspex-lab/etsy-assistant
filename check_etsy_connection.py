import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY", "").strip()

SHOP_ID = "17802627"
LISTING_ID = "960222018"

TOKEN_FILE = "etsy_token.json"

BASE_URL = "https://openapi.etsy.com/v3/application"


def load_token():
    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def get_headers():
    token_data = load_token()

    return {
        "x-api-key": ETSY_API_KEY,
        "Authorization": f"Bearer {token_data['access_token']}",
    }


def check(name, url):

    print("=" * 60)
    print(name)
    print(url)

    response = requests.get(
        url,
        headers=get_headers()
    )

    print("STATUS:", response.status_code)
    print(response.text[:2000])


def main():

    print("=" * 60)
    print("ETSY CONNECTION CHECK")
    print("=" * 60)

    check(
        "USER ME",
        f"{BASE_URL}/users/me"
    )

    check(
        "SHOP LISTINGS",
        f"{BASE_URL}/shops/{SHOP_ID}/listings/active"
    )

    check(
        "ONE LISTING",
        f"{BASE_URL}/listings/{LISTING_ID}"
    )

    check(
        "LISTING IMAGES",
        f"{BASE_URL}/listings/{LISTING_ID}/images"
    )


if __name__ == "__main__":
    main()