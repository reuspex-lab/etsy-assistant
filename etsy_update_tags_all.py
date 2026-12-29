import os
import json
import time
import requests
from dotenv import load_dotenv

load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET").strip()
SHOP_NAME = os.getenv("SHOP_NAME").strip()

TOKEN_FILE = "etsy_token.json"

TAGS = ",".join([
    "matcha bowl",
    "chawan",
    "wabi sabi",
    "tea ceremony",
    "japanese pottery",
    "ceramic bowl",
    "handmade pottery",
    "stoneware",
    "ceramic art",
    "artisan pottery",
    "rustic decor",
    "tea bowl",
    "japanese ceramics"
])

with open(TOKEN_FILE, "r", encoding="utf-8") as f:
    token_data = json.load(f)

headers = {
    "Authorization": f"Bearer {token_data['access_token']}",
    "x-api-key": f"{ETSY_API_KEY}:{ETSY_SHARED_SECRET}",
    "Content-Type": "application/x-www-form-urlencoded",
}

shop_url = f"https://api.etsy.com/v3/application/shops?shop_name={SHOP_NAME}"
shop_response = requests.get(shop_url, headers=headers)
shop_id = shop_response.json()["results"][0]["shop_id"]

listings_url = f"https://api.etsy.com/v3/application/shops/{shop_id}/listings/active?limit=100"
response = requests.get(listings_url, headers=headers)
listings = response.json()["results"]

print("SHOP ID:", shop_id)
print("ACTIVE LISTINGS:", len(listings))

for i, item in enumerate(listings, start=1):
    listing_id = item["listing_id"]

    url = f"https://api.etsy.com/v3/application/shops/{shop_id}/listings/{listing_id}"

    payload = {
        "tags": TAGS
    }

    response = requests.patch(
        url,
        headers=headers,
        data=payload
    )

    print("\n====================")
    print(f"{i}/{len(listings)}")
    print("LISTING ID:", listing_id)
    print("STATUS:", response.status_code)
    print(response.text[:500])

    time.sleep(1)

print("\nDONE")