import os
import json
import time
import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

ETSY_API_KEY = os.getenv("ETSY_API_KEY").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET").strip()
SHOP_NAME = os.getenv("SHOP_NAME").strip()

TOKEN_FILE = "etsy_token.json"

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


def generate_text(old_title, old_description):
    prompt = f"""
You are an Etsy SEO expert.

Create:
1. New SEO optimized Etsy title
2. New beautiful Etsy description

Product title:
{old_title}

Old description:
{old_description}

Return exactly:

Title:
Description:
"""

    result = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    text = result.choices[0].message.content

    if "Description:" not in text:
        return old_title, old_description

    new_title = text.split("Description:")[0].replace("Title:", "").strip()
    new_description = text.split("Description:")[1].strip()

    return new_title[:140], new_description


def update_listing(listing_id, new_title, new_description):
    url = f"https://api.etsy.com/v3/application/shops/{shop_id}/listings/{listing_id}"

    payload = {
        "title": new_title,
        "description": new_description,
        "tags": [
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
        ]
    }

    response = requests.patch(
        url,
        headers=headers,
        data=payload
    )

    print("PATCH:", listing_id, response.status_code)
    print(response.text)


for i, item in enumerate(listings, start=1):
    listing_id = item["listing_id"]
    old_title = item.get("title", "")
    old_description = item.get("description", "")

    print("\n==============================")
    print(f"{i}/{len(listings)}")
    print("LISTING ID:", listing_id)
    print("OLD TITLE:", old_title)

    new_title, new_description = generate_text(old_title, old_description)

    print("NEW TITLE:", new_title)

    update_listing(
        listing_id=listing_id,
        new_title=new_title,
        new_description=new_description
    )

    time.sleep(1)

print("\nDONE")