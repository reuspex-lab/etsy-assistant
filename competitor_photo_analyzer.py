import os
import json
import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY").strip()

client = OpenAI(api_key=OPENAI_API_KEY)

KEYWORDS = [
    "matcha bowl",
    "chawan",
    "wabi sabi ceramic bowl",
    "japanese tea bowl",
    "handmade ceramic bowl"
]

HEADERS = {
    "x-api-key": f"{ETSY_API_KEY}:{ETSY_SHARED_SECRET}"
}

REPORT_FILE = "competitor_photo_report.txt"


def search_etsy(keyword):
    url = "https://api.etsy.com/v3/application/listings/active"
    params = {
        "keywords": keyword,
        "limit": 10
    }

    response = requests.get(url, headers=HEADERS, params=params)
    print("SEARCH:", keyword, response.status_code)

    if response.status_code != 200:
        print(response.text)
        return []

    return response.json().get("results", [])


def get_listing_images(listing_id):
    url = f"https://api.etsy.com/v3/application/listings/{listing_id}/images"

    response = requests.get(url, headers=HEADERS)

    if response.status_code != 200:
        print("IMAGE ERROR:", listing_id, response.status_code)
        return []

    return response.json().get("results", [])


def analyze_photo(image_url, title):
    prompt = f"""
Analyze this Etsy competitor product photo.

Product title:
{title}

Evaluate:
1. Background
2. Lighting
3. Camera angle
4. Cropping
5. Color style
6. Use of hands or props
7. Whether it looks professional
8. Why it may attract buyers
9. What style we should copy for CeramicArtGD

Return short practical notes.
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


all_reports = []

for keyword in KEYWORDS:
    listings = search_etsy(keyword)

    for item in listings:
        listing_id = item.get("listing_id")
        title = item.get("title", "")

        images = get_listing_images(listing_id)

        if not images:
            continue

        image_url = images[0].get("url_fullxfull")

        if not image_url:
            continue

        print("\n==============================")
        print("KEYWORD:", keyword)
        print("LISTING:", listing_id)
        print("TITLE:", title)
        print("IMAGE:", image_url)

        analysis = analyze_photo(image_url, title)

        report = f"""
==============================
KEYWORD: {keyword}
LISTING ID: {listing_id}
TITLE: {title}
IMAGE: {image_url}

ANALYSIS:
{analysis}
"""

        print(analysis)

        all_reports.append(report)


with open(REPORT_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(all_reports))

print("\nDONE")
print("REPORT SAVED:", REPORT_FILE)