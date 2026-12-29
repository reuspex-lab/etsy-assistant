import os
import json
import csv
import requests
from dotenv import load_dotenv

load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY", "").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET", "").strip()

SHOP_ID = "17802627"
TOKEN_FILE = "etsy_token.json"

BASE_URL = "https://api.etsy.com/v3/application"
CSV_FILE = "etsy_listings.csv"


def load_token():
    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def get_headers():
    token_data = load_token()

    return {
        "x-api-key": f"{ETSY_API_KEY}:{ETSY_SHARED_SECRET}",
        "Authorization": f"Bearer {token_data['access_token']}",
    }


def fetch_all_active_listings():
    headers = get_headers()

    all_listings = []
    limit = 25
    offset = 0

    while True:
        url = f"{BASE_URL}/shops/{SHOP_ID}/listings/active"

        params = {
            "limit": limit,
            "offset": offset
        }

        response = requests.get(url, headers=headers, params=params)

        print("GET:", response.url)
        print("STATUS:", response.status_code)

        if response.status_code != 200:
            print(response.text)
            break

        data = response.json()
        results = data.get("results", [])

        if not results:
            break

        all_listings.extend(results)

        print("TOTAL LOADED:", len(all_listings))

        if len(results) < limit:
            break

        offset += limit

    return all_listings


def save_csv(listings):
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "listing_id",
                "title",
                "state",
                "price",
                "quantity",
                "url"
            ]
        )

        writer.writeheader()

        for item in listings:
            listing_id = item.get("listing_id", "")

            writer.writerow({
                "listing_id": listing_id,
                "title": item.get("title", ""),
                "state": item.get("state", ""),
                "price": item.get("price", {}).get("amount", ""),
                "quantity": item.get("quantity", ""),
                "url": f"https://www.etsy.com/listing/{listing_id}"
            })


def main():
    print("=" * 60)
    print("EXPORT ALL ETSY ACTIVE LISTINGS")
    print("=" * 60)

    listings = fetch_all_active_listings()

    print("=" * 60)
    print("LISTINGS FOUND:", len(listings))
    print("=" * 60)

    save_csv(listings)

    print("CSV SAVED:", CSV_FILE)
    print("DONE")


if __name__ == "__main__":
    main()