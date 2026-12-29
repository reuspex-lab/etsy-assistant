import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET").strip()
SHOP_NAME = os.getenv("SHOP_NAME").strip()

with open("etsy_token.json", "r", encoding="utf-8") as f:
    token_data = json.load(f)

headers = {
    "Authorization": f"Bearer {token_data['access_token']}",
    "x-api-key": f"{ETSY_API_KEY}:{ETSY_SHARED_SECRET}",
}

shop_url = f"https://api.etsy.com/v3/application/shops?shop_name={SHOP_NAME}"
shop_id = requests.get(shop_url, headers=headers).json()["results"][0]["shop_id"]

url = f"https://api.etsy.com/v3/application/shops/{shop_id}/listings/active?limit=100"
data = requests.get(url, headers=headers).json()

print("SHOP ID:", shop_id)
print("ACTIVE LISTINGS:", len(data["results"]))

for item in data["results"]:
    print("\n==============================")
    print("ID:", item.get("listing_id"))
    print("TITLE:", item.get("title"))
    print("TITLE LENGTH:", len(item.get("title", "")))
    print("DESCRIPTION LENGTH:", len(item.get("description", "")))
    print("TAGS:", item.get("tags"))
    print("MATERIALS:", item.get("materials"))
    print("PRICE:", item.get("price", {}).get("amount"))
    print("QUANTITY:", item.get("quantity"))
    print("STATE:", item.get("state"))

    problems = []

    if len(item.get("title", "")) < 60:
        problems.append("Title may be too short")

    if len(item.get("description", "")) < 500:
        problems.append("Description may be too short")

    if not item.get("tags") or len(item.get("tags")) < 13:
        problems.append("Less than 13 tags")

    if not item.get("materials"):
        problems.append("No materials")

    if not item.get("price"):
        problems.append("No price")

    if not item.get("quantity"):
        problems.append("No quantity")

    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("-", p)
    else:
        print("STATUS: OK")

print("\nAUDIT DONE")