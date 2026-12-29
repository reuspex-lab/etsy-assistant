import os
import json
import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY", "").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET", "").strip()
SHOP_NAME = os.getenv("SHOP_NAME", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()

TOKEN_FILE = "etsy_token.json"
REPORT_FILE = "ceramicartgd_photo_audit_report.txt"

client = OpenAI(api_key=OPENAI_API_KEY)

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

shop_data = shop_response.json()
shop_id = shop_data["results"][0]["shop_id"]

print("SHOP ID:", shop_id)

listings_url = f"https://api.etsy.com/v3/application/shops/{shop_id}/listings/active?limit=100"
listings_response = requests.get(listings_url, headers=headers)

print("LISTINGS STATUS:", listings_response.status_code)

if listings_response.status_code != 200:
    print(listings_response.text)
    raise Exception("Cannot get listings")

listings = listings_response.json()["results"]

print("ACTIVE LISTINGS:", len(listings))

photo_standard = """
CeramicArtGD photo standard:
warm natural light, beige/wood/linen/stone background,
clean composition, close ceramic object, minimal props,
Japanese wabi-sabi atmosphere, premium handmade ceramic feeling.
"""

all_reports = []

def get_images(listing_id):
    url = f"https://api.etsy.com/v3/application/listings/{listing_id}/images"
    response = requests.get(url, headers=headers)

    print("IMAGES STATUS:", listing_id, response.status_code)

    if response.status_code != 200:
        print(response.text)
        return []

    return response.json().get("results", [])


def analyze_image(image_url, title):
    prompt = f"""
Analyze this CeramicArtGD Etsy product photo.

Product title:
{title}

Compare it to this standard:
{photo_standard}

Give:
1. Score from 1 to 10
2. Background quality
3. Lighting quality
4. Thumbnail strength
5. Composition
6. Problems
7. What should be improved
8. Should this be first photo: yes/no
9. Short recommendation
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_url
                        }
                    }
                ]
            }
        ]
    )

    return response.choices[0].message.content


for i, item in enumerate(listings, start=1):
    listing_id = item["listing_id"]
    title = item.get("title", "")

    print("\n==============================")
    print(f"{i}/{len(listings)}")
    print("LISTING ID:", listing_id)
    print("TITLE:", title)

    images = get_images(listing_id)

    if not images:
        print("NO IMAGES")
        continue

    image_url = images[0].get("url_fullxfull")

    if not image_url:
        print("NO IMAGE URL")
        continue

    print("IMAGE:", image_url)

    analysis = analyze_image(image_url, title)

    print(analysis)

    report = f"""
==============================
LISTING ID: {listing_id}
TITLE: {title}
IMAGE: {image_url}

ANALYSIS:
{analysis}
"""

    all_reports.append(report)


with open(REPORT_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(all_reports))

print("\nDONE")
print("REPORT SAVED:", REPORT_FILE)