import os
import json
import base64
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

INPUT_ROOT = Path("etsy_photos_original")
OUTPUT_ROOT = Path("etsy_photos_fixed")

VALID_EXTENSIONS = [".jpg", ".jpeg", ".png"]

PROMPT = """
Edit this Etsy ceramic product photo.

IMPORTANT:
Keep the ceramic item realistic and authentic.

Do NOT redesign the object.
Do NOT change ceramic shape.
Do NOT change glaze.
Do NOT invent details.
Do NOT remove handmade imperfections.

Only:
- clean the background
- create premium white Etsy studio background
- center the object
- add soft realistic shadow
- slightly improve lighting and sharpness

The final image must look like a real Etsy product photo.
"""

OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)


def load_status(status_file):
    if not status_file.exists():
        return {}

    try:
        with open(status_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


def save_status(status_file, data):
    with open(status_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def process_image(input_path, output_path):

    if output_path.exists() and output_path.stat().st_size > 0:
        print(f"SKIP EXISTING: {output_path.name}")
        return

    print(f"PROCESSING: {input_path.name}")

    with open(input_path, "rb") as image_file:

        result = client.images.edit(
            model="gpt-image-1",
            image=image_file,
            prompt=PROMPT
        )

    image_base64 = result.data[0].b64_json
    image_bytes = base64.b64decode(image_base64)

    with open(output_path, "wb") as f:
        f.write(image_bytes)

    print(f"SAVED: {output_path.name}")


def get_listing_folders():

    folders = []

    for item in INPUT_ROOT.iterdir():
        if item.is_dir():
            folders.append(item)

    folders.sort()

    return folders


def listing_completed(output_folder):

    status_file = output_folder / "processing_status.json"

    if not status_file.exists():
        return False

    status = load_status(status_file)

    return status.get("status") == "completed"


def process_listing(listing_folder):

    listing_name = listing_folder.name

    print("=" * 60)
    print(f"PROCESS LISTING: {listing_name}")
    print("=" * 60)

    output_folder = OUTPUT_ROOT / listing_name
    output_folder.mkdir(parents=True, exist_ok=True)

    status_file = output_folder / "processing_status.json"

    if listing_completed(output_folder):
        print("ALREADY COMPLETED")
        return False

    images = []

    for file in listing_folder.iterdir():

        if file.suffix.lower() in VALID_EXTENSIONS:
            images.append(file)

    images.sort()

    if not images:
        print("NO IMAGES FOUND")
        return False

    for image_path in images:

        output_path = output_folder / image_path.name

        process_image(image_path, output_path)

    save_status(status_file, {
        "listing": listing_name,
        "status": "completed",
        "images_processed": len(images)
    })

    print("=" * 60)
    print("LISTING FINISHED")
    print("=" * 60)

    return True


def main():

    folders = get_listing_folders()

    if not folders:
        print("NO LISTINGS FOUND")
        return

    for listing_folder in folders:

        output_folder = OUTPUT_ROOT / listing_folder.name

        if listing_completed(output_folder):
            print(f"SKIP COMPLETED: {listing_folder.name}")
            continue

        processed = process_listing(listing_folder)

        if processed:
            print("STOP AFTER ONE LISTING")
            return

    print("ALL LISTINGS COMPLETED")


if __name__ == "__main__":
    main()