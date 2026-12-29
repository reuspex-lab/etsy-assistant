import os
import re
import json
import requests
from dotenv import load_dotenv

load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY", "").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET", "").strip()
SHOP_NAME = os.getenv("SHOP_NAME", "").strip()

TOKEN_FILE = "etsy_token.json"
OUTPUT_DIR = "etsy_photos_original"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def safe_name(text, max_len=45):
    text = re.sub(r'[<>:"/\\|?*]', "", text)
    text = re.sub(r"\s+", "_", text)
    return text[:max_len]


with open(TOKEN_FILE, "r", encoding="utf-8") as f:
    token_data = json.load(f)

headers = {
    "Authorization": f"Bearer {token_data['access_token']}",
    "x-api-key": f"{ETSY_API_KEY}:{ETSY_SHARED_SECRET}",
}

shop_url = f"https://api.etsy.com/v3/application/shops?shop_name={SHOP_NAME}"
shop_response = requests.get(shop_url, headers=headers)

print("SHOP STATUS:", shop_response.status_code)

if shop_response.status_code != 200:
    print(shop_response.text)
    raise Exception("Cannot get shop")

shop_id = shop_response.json()["results"][0]["shop_id"]

listings_url = f"https://api.etsy.com/v3/application/shops/{shop_id}/listings/active?limit=100"
listings_response = requests.get(listings_url, headers=headers)

print("LISTINGS STATUS:", listings_response.status_code)

if listings_response.status_code != 200:
    print(listings_response.text)
    raise Exception("Cannot get listings")

listings = listings_response.json()["results"]

print("ACTIVE LISTINGS:", len(listings))

for i, item in enumerate(listings, start=1):
    listing_id = item["listing_id"]
    title = safe_name(item.get("title", ""))

    folder = os.path.join(OUTPUT_DIR, f"{listing_id}_{title}")
    os.makedirs(folder, exist_ok=True)

    images_url = f"https://api.etsy.com/v3/application/listings/{listing_id}/images"
    images_response = requests.get(images_url, headers=headers)

    print("\n==============================")
    print(f"{i}/{len(listings)}")
    print("LISTING ID:", listing_id)
    print("TITLE:", title)
    print("IMAGES STATUS:", images_response.status_code)

    if images_response.status_code != 200:
        print(images_response.text)
        continue

    images = images_response.json().get("results", [])

    for n, img in enumerate(images, start=1):
        image_url = img.get("url_fullxfull")

        if not image_url:
            continue

        file_path = os.path.join(folder, f"photo_{n}.jpg")

        try:
            img_data = requests.get(image_url, timeout=30).content

            with open(file_path, "wb") as f:
                f.write(img_data)

            print("SAVED:", file_path)

        except Exception as e:
            print("SAVE ERROR:", file_path)
            print(e)

print("\nDONE")
print("PHOTOS SAVED TO:", OUTPUT_DIR)