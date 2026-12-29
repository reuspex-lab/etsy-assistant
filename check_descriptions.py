import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY", "").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET", "").strip()
SHOP_NAME = os.getenv("SHOP_NAME", "").strip()

TOKEN_FILE = "etsy_token.json"

with open(TOKEN_FILE, "r", encoding="utf-8") as f:
    token_data = json.load(f)

headers = {
    "Authorization": f"Bearer {token_data['access_token']}",
    "x-api-key": f"{ETSY_API_KEY}:{ETSY_SHARED_SECRET}",
}

shop_url = f"https://api.etsy.com/v3/application/shops?shop_name={SHOP_NAME}"
shop_response = requests.get(shop_url, headers=headers)
shop_id = shop_response.json()["results"][0]["shop_id"]

url = f"https://api.etsy.com/v3/application/shops/{shop_id}/listings/active?limit=5"
response = requests.get(url, headers=headers)

data = response.json()

for item in data["results"]:
    print("\n====================")
    print("ID:", item["listing_id"])
    print("TITLE:", item["title"])
    print("DESCRIPTION:")
    print(item.get("description", "")[:1000])