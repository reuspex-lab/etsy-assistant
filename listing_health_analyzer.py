import csv
import json
from datetime import datetime
from pathlib import Path


LISTINGS_FILE = Path("etsy_listings.csv")
PHOTO_RANKING_FILE = Path("photo_ranking_reports/photo_ranking_report.json")
OUTPUT_FOLDER = Path("listing_health_reports")
OUTPUT_FILE = OUTPUT_FOLDER / "listing_health_report.json"


def safe_len(value):
    if value is None:
        return 0
    return len(str(value).strip())


def score_title(title):
    length = safe_len(title)

    if length < 40:
        return 40, "Title too short"

    if length > 140:
        return 60, "Title too long"

    return 90, "Title length acceptable"


def score_description(description):
    length = safe_len(description)

    if length < 300:
        return 40, "Description too short"

    if length < 700:
        return 70, "Description could be richer"

    return 90, "Description acceptable"


def score_tags(row):
    tag_fields = []

    for key in row.keys():
        if "tag" in key.lower():
            value = row.get(key, "")
            if value and str(value).strip():
                tag_fields.append(value)

    count = len(tag_fields)

    if count < 5:
        return 35, "Too few tags"

    if count < 10:
        return 65, "Tags could be stronger"

    return 90, "Tags acceptable"


def score_photos(listing_id, photo_data):
    matched_key = None

    for key in photo_data.keys():
        if key.startswith(str(listing_id)):
            matched_key = key
            break

    if not matched_key:
        return 30, "No photo ranking data"

    photos = photo_data[matched_key]

    if len(photos) < 3:
        return 40, "Too few photos"

    best_score = photos[0].get("total_score", 0)

    if best_score < 35:
        return 45, "Weak main photo candidate"

    if best_score < 55:
        return 70, "Photo quality acceptable but improvable"

    return 90, "Photo quality strong"


def analyze_listing(row, photo_data):
    listing_id = (
        row.get("listing_id")
        or row.get("id")
        or row.get("Listing ID")
        or row.get("ID")
        or ""
    )

    title = (
        row.get("title")
        or row.get("Title")
        or ""
    )

    description = (
        row.get("description")
        or row.get("Description")
        or ""
    )

    title_score, title_note = score_title(title)
    description_score, description_note = score_description(description)
    tag_score, tag_note = score_tags(row)
    photo_score, photo_note = score_photos(listing_id, photo_data)

    total_score = round(
        title_score * 0.25
        + description_score * 0.25
        + tag_score * 0.20
        + photo_score * 0.30,
        2
    )

    if total_score < 50:
        priority = "high"
    elif total_score < 75:
        priority = "medium"
    else:
        priority = "low"

    return {
        "listing_id": listing_id,
        "title": title,
        "total_score": total_score,
        "priority": priority,
        "scores": {
            "title": title_score,
            "description": description_score,
            "tags": tag_score,
            "photos": photo_score,
        },
        "notes": {
            "title": title_note,
            "description": description_note,
            "tags": tag_note,
            "photos": photo_note,
        },
        "recommended_ai_actions": [
            "rewrite_title" if title_score < 80 else None,
            "rewrite_description" if description_score < 80 else None,
            "rewrite_tags" if tag_score < 80 else None,
            "refresh_photos" if photo_score < 80 else None,
        ],
    }


def main():
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    if not LISTINGS_FILE.exists():
        print(f"Не найден файл: {LISTINGS_FILE}")
        return

    if PHOTO_RANKING_FILE.exists():
        with open(PHOTO_RANKING_FILE, "r", encoding="utf-8") as f:
            photo_data = json.load(f)
    else:
        photo_data = {}

    results = []

    with open(LISTINGS_FILE, "r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)

        for row in reader:
            results.append(analyze_listing(row, photo_data))

    report = {
        "created_at": datetime.now().isoformat(),
        "total_listings": len(results),
        "summary": {
            "high_priority": len([r for r in results if r["priority"] == "high"]),
            "medium_priority": len([r for r in results if r["priority"] == "medium"]),
            "low_priority": len([r for r in results if r["priority"] == "low"]),
        },
        "listings": results,
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"Создан отчёт здоровья listings: {OUTPUT_FILE}")
    print("Готово.")


if __name__ == "__main__":
    main()