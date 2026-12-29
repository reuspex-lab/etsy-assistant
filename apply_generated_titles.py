import os
import json
import time
import subprocess
import requests

from dotenv import load_dotenv

load_dotenv()

ETSY_API_KEY = os.getenv("ETSY_API_KEY", "").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET", "").strip()

SHOP_ID = "17802627"

TOKEN_FILE = "etsy_token.json"
TITLES_FILE = "generated_titles.json"

BASE_URL = "https://api.etsy.com/v3/application"


def refresh_token():
    print("=" * 60)
    print("REFRESH TOKEN")
    print("=" * 60)

    subprocess.run(
        ["py", "refresh_etsy_token.py"],
        check=False
    )


def load_token():
    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def get_headers():
    token_data = load_token()

    return {
        "x-api-key": f"{ETSY_API_KEY}:{ETSY_SHARED_SECRET}",
        "Authorization": f"Bearer {token_data['access_token']}",
        "Content-Type": "application/x-www-form-urlencoded",
    }


def update_title(headers, listing_id, new_title):
    url = f"{BASE_URL}/shops/{SHOP_ID}/listings/{listing_id}"

    new_title = new_title[:140]

    payload = {
        "title": new_title
    }

    response = requests.patch(
        url,
        headers=headers,
        data=payload
    )

    print("=" * 60)
    print("LISTING_ID:", listing_id)
    print("STATUS:", response.status_code)
    print("NEW TITLE:", new_title)

    if response.status_code not in [200, 201]:
        print(response.text)
        return False

    return True


def main():
    refresh_token()

    print("=" * 60)
    print("APPLY GENERATED TITLES TO ETSY")
    print("=" * 60)

    if not os.path.exists(TITLES_FILE):
        print("ERROR: generated_titles.json not found")
        return

    with open(TITLES_FILE, "r", encoding="utf-8") as f:
        titles = json.load(f)

    headers = get_headers()

    success = 0
    failed = 0

    for item in titles:
        listing_id = str(item.get("listing_id", "")).strip()
        new_title = str(item.get("new_title", "")).strip()

        if not listing_id or not new_title:
            continue

        ok = update_title(
            headers=headers,
            listing_id=listing_id,
            new_title=new_title
        )

        if ok:
            success += 1
        else:
            failed += 1

        time.sleep(1)

    print("=" * 60)
    print("DONE")
    print("UPDATED:", success)
    print("FAILED:", failed)
    print("=" * 60)


if __name__ == "__main__":
    main()