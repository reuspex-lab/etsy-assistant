import csv
import json
import os
from pathlib import Path

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

INPUT_FILE = Path("etsy_listings.csv")
OUTPUT_FILE = Path("generated_titles.json")


def generate_title(old_title):
    prompt = f"""
Rewrite this Etsy product title.

Rules:

ABSOLUTE BAN:
Do NOT start title with:
Handmade
Japanese
Handmade Japanese
Wabi Sabi
Wabi-Sabi
Ceramic
Matcha
Chawan

The first words MUST describe the actual object.

Use openings such as:
Rustic Tea Bowl
Wood-Fired Tea Bowl
Wheel-Thrown Bowl
Pinched Clay Bowl
Kurinuki Tea Bowl
Ash Glazed Bowl
Textured Stoneware Bowl
Earthy Tea Bowl
Organic Tea Cup
Handbuilt Vessel
High-Fired Bowl
Raku Fired Cup
Minimalist Vase
Sculptural Clay Bowl
Stoneware Tea Cup
Flame Marked Bowl

Every title must be different.

Japanese, Wabi Sabi, Matcha, Chawan and Tea Ceremony keywords may appear later in the title.

Maximum 140 characters.

Original title:
{old_title}

Return ONLY the new title.
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()


def main():
    results = []

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            listing_id = row.get("listing_id")
            title = row.get("title")

            if not title:
                continue

            print(f"Generating title for {listing_id}")

            new_title = generate_title(title)

            results.append({
                "listing_id": listing_id,
                "old_title": title,
                "new_title": new_title
            })

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("DONE")


if __name__ == "__main__":
    main()