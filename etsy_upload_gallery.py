import os
import json
import base64
import shutil
import subprocess
import requests
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()

ETSY_API_KEY = os.getenv("ETSY_API_KEY", "").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET", "").strip()

SHOP_ID = "17802627"

TOKEN_FILE = Path("etsy_token.json")

TEMP_FOLDER = Path("temp_work")

MEMORY_FOLDER = Path("shop_memory")
MEMORY_FOLDER.mkdir(exist_ok=True)

PROCESSED_FILE = MEMORY_FOLDER / "processed_listings.json"

CSV_FILE = "etsy_listings.csv"

BASE_URL = "https://openapi.etsy.com/v3/application"

MAX_IMAGES = 10

client = OpenAI(api_key=OPENAI_API_KEY)

EDIT_PROMPT = """
Professional premium Etsy product photography.

Keep ceramic object REAL and AUTHENTIC.

DO NOT:
- redesign object
- change shape
- change glaze
- invent details
- remove handmade texture
- change angle, crop, or position of the object
- add hands, people, or any new objects to the frame
- create new compositions or scenes
- reuse or reference any photo from previous runs or previous listings — use only the input photo from this run

DO:
- improve lighting
- improve sharpness
- improve shadows
- create premium clean background, matching the style already used in the existing Etsy listing photos (Геннадий Дворкин, ceramicartgd.com)
- create consistent Etsy gallery style
- make photo modern and premium
- preserve natural handmade feeling

Output exactly one processed photo per input photo — no additional variations.
"""

EDIT_PROMPT_HAND = """
Professional premium Etsy product photography.

Keep ceramic object REAL and AUTHENTIC.

DO NOT:
- redesign object
- change shape
- change glaze
- invent details
- remove handmade texture
- change angle, crop, or position of the object
- add any new objects to the frame besides one natural hand
- create new compositions or scenes
- reuse or reference any photo from previous runs or previous listings — use only the input photo from this run

DO:
- improve lighting
- improve sharpness
- improve shadows
- create premium clean background, matching the style already used in the existing Etsy listing photos (Геннадий Дворкин, ceramicartgd.com)
- create consistent Etsy gallery style
- make photo modern and premium
- preserve natural handmade feeling
- show the ceramic object naturally held in one human hand or resting on an open palm, to give the viewer a sense of scale

Output exactly one processed photo per input photo — no additional variations.
"""

OUTPUT_SIZE = "1024x1024"


def load_token():

    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def get_headers():

    token_data = load_token()

    return {
        "x-api-key": f"{ETSY_API_KEY}:{ETSY_SHARED_SECRET}",
        "Authorization": f"Bearer {token_data['access_token']}",
    }


def clean_temp():

    if TEMP_FOLDER.exists():

        if TEMP_FOLDER.is_dir():
            shutil.rmtree(TEMP_FOLDER)

        else:
            TEMP_FOLDER.unlink()

    TEMP_FOLDER.mkdir(exist_ok=True)


def load_processed():

    if not PROCESSED_FILE.exists():
        return []

    with open(PROCESSED_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_processed(processed):

    with open(PROCESSED_FILE, "w", encoding="utf-8") as f:
        json.dump(processed, f, indent=4)


def get_next_listing():

    if not os.path.exists(CSV_FILE):
        print("ERROR: etsy_listings.csv not found")
        return None

    df = pd.read_csv(CSV_FILE)

    processed = load_processed()

    for _, row in df.iterrows():

        listing_id = str(row["listing_id"])

        if listing_id not in processed:

            return {
                "listing_id": listing_id,
                "title": str(row.get("title", "NO TITLE"))
            }

    return None


def get_listing_images(headers, listing_id):

    url = f"{BASE_URL}/listings/{listing_id}/images"

    response = requests.get(
        url,
        headers=headers
    )

    print("GET IMAGES:", response.status_code)

    if response.status_code != 200:
        print(response.text)
        return []

    return response.json().get("results", [])


def download_images(images):

    files = []

    for index, image in enumerate(images[:MAX_IMAGES], start=1):

        image_url = image.get("url_fullxfull")

        if not image_url:
            continue

        response = requests.get(image_url)

        if response.status_code != 200:
            continue

        filename = TEMP_FOLDER / f"photo_{index}.jpg"

        with open(filename, "wb") as f:
            f.write(response.content)

        files.append(filename)

        print(f"DOWNLOADED: {filename.name}")

    return files


def edit_image(input_path, output_path, allow_hand=False):

    print(f"AI EDIT: {input_path.name}")

    prompt = EDIT_PROMPT_HAND if allow_hand else EDIT_PROMPT

    with open(input_path, "rb") as image_file:

        result = client.images.edit(
            model="gpt-image-2",
            image=image_file,
            prompt=prompt,
            size=OUTPUT_SIZE
        )

    image_base64 = result.data[0].b64_json

    image_bytes = base64.b64decode(image_base64)

    with open(output_path, "wb") as f:
        f.write(image_bytes)

    print(f"READY: {output_path.name}")


def process_images(files):

    ready_files = []

    for index, input_file in enumerate(files, start=1):

        output_file = TEMP_FOLDER / f"ready_{index}.png"

        edit_image(
            input_path=input_file,
            output_path=output_file
        )

        ready_files.append(output_file)

    return ready_files


def delete_old_image(headers, listing_id, image_id):

    url = f"{BASE_URL}/shops/{SHOP_ID}/listings/{listing_id}/images/{image_id}"

    response = requests.delete(
        url,
        headers=headers
    )

    print(f"DELETE IMAGE {image_id}: {response.status_code}")


def upload_image(headers, listing_id, image_path, rank):

    url = f"{BASE_URL}/shops/{SHOP_ID}/listings/{listing_id}/images"

    with open(image_path, "rb") as img:

        files = {
            "image": img
        }

        data = {
            "rank": rank
        }

        response = requests.post(
            url,
            headers=headers,
            files=files,
            data=data
        )

    print(f"UPLOAD {image_path.name} rank {rank}: {response.status_code}")

    if response.status_code not in [200, 201]:
        print(response.text)
        return False

    return True


def main():

    print("=" * 60)
    print("REFRESH TOKEN")
    print("=" * 60)

    subprocess.run(
        ["python", "refresh_etsy_token.py"],
        check=False
    )

    print("=" * 60)
    print("PROCESS NEXT ONE LISTING")
    print("=" * 60)

    clean_temp()

    headers = get_headers()

    listing = get_next_listing()

    if not listing:
        print("NO NEW LISTINGS")
        return

    listing_id = listing["listing_id"]
    title = listing["title"]

    print("LISTING_ID:", listing_id)
    print("TITLE:", title)

    old_images = get_listing_images(
        headers=headers,
        listing_id=listing_id
    )

    if not old_images:
        print("STOP: no images")
        return

    downloaded = download_images(old_images)

    if not downloaded:
        print("STOP: download failed")
        return

    print("=" * 60)
    print("AI PROCESSING")
    print("=" * 60)

    ready_files = process_images(downloaded)

    if not ready_files:
        print("STOP: AI failed")
        return

    print("=" * 60)
    print("DELETE OLD IMAGES")
    print("=" * 60)

    for image in old_images:

        image_id = image.get("listing_image_id")

        if image_id:
            delete_old_image(
                headers=headers,
                listing_id=listing_id,
                image_id=image_id
            )

    print("=" * 60)
    print("UPLOAD NEW IMAGES")
    print("=" * 60)

    uploaded_ok = True

    for rank, image_path in enumerate(ready_files, start=1):

        ok = upload_image(
            headers=headers,
            listing_id=listing_id,
            image_path=image_path,
            rank=rank
        )

        if not ok:
            uploaded_ok = False

    if not uploaded_ok:
        print("STOP: upload failed")
        return

    processed = load_processed()

    processed.append(listing_id)

    save_processed(processed)

    clean_temp()

    print("=" * 60)
    print("DONE FOR REVIEW")
    print("=" * 60)

    print("LISTING_ID:", listing_id)
    print("TITLE:", title)
    print("PHOTOS:", len(ready_files))
    print()
    print("ETSY URL:")
    print(f"https://www.etsy.com/listing/{listing_id}")


if __name__ == "__main__":
    main()