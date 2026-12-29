from pathlib import Path
from PIL import Image, ImageFilter, ImageStat
import json
import csv


INPUT_FOLDER = Path("etsy_photos_styled")
REPORT_FOLDER = Path("photo_ranking_reports")

VALID_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp"]


def image_score(image_path: Path) -> dict:
    img = Image.open(image_path).convert("RGB")
    w, h = img.size

    gray = img.convert("L")

    # Резкость
    edges = gray.filter(ImageFilter.FIND_EDGES)
    sharpness = ImageStat.Stat(edges).mean[0]

    # Контраст
    contrast = ImageStat.Stat(gray).stddev[0]

    # Размер объекта — грубая оценка по отличию от фона
    pixels = img.resize((300, 300))
    bg_sample = pixels.getpixel((5, 5))

    object_pixels = 0
    xs = []
    ys = []

    for y in range(300):
        for x in range(300):
            r, g, b = pixels.getpixel((x, y))
            diff = abs(r - bg_sample[0]) + abs(g - bg_sample[1]) + abs(b - bg_sample[2])

            if diff > 35:
                object_pixels += 1
                xs.append(x)
                ys.append(y)

    object_ratio = object_pixels / (300 * 300)

    if xs and ys:
        center_x = (min(xs) + max(xs)) / 2
        center_y = (min(ys) + max(ys)) / 2

        center_offset = abs(center_x - 150) + abs(center_y - 150)
        centering_score = max(0, 100 - center_offset)
    else:
        centering_score = 0

    # Etsy thumbnail logic
    size_score = min(object_ratio * 200, 100)

    total_score = (
        sharpness * 0.25
        + contrast * 0.25
        + centering_score * 0.30
        + size_score * 0.20
    )

    return {
        "file": str(image_path),
        "sharpness": round(sharpness, 2),
        "contrast": round(contrast, 2),
        "object_ratio": round(object_ratio, 4),
        "centering_score": round(centering_score, 2),
        "size_score": round(size_score, 2),
        "total_score": round(total_score, 2),
    }


def rank_listing_photos(listing_folder: Path) -> list:
    photos = []

    for file_path in listing_folder.iterdir():
        if file_path.is_file() and file_path.suffix.lower() in VALID_EXTENSIONS:
            try:
                photos.append(image_score(file_path))
            except Exception as e:
                print(f"Ошибка анализа {file_path}: {e}")

    photos.sort(key=lambda x: x["total_score"], reverse=True)
    return photos


def main():
    REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

    if not INPUT_FOLDER.exists():
        print(f"Папка не найдена: {INPUT_FOLDER}")
        return

    all_results = {}

    listing_folders = [p for p in INPUT_FOLDER.iterdir() if p.is_dir()]

    print(f"Найдено папок товаров: {len(listing_folders)}")

    for listing_folder in listing_folders:
        print(f"Анализируем: {listing_folder.name}")

        ranked = rank_listing_photos(listing_folder)

        if not ranked:
            print("Фото не найдены.")
            continue

        all_results[listing_folder.name] = ranked

        csv_path = REPORT_FOLDER / f"{listing_folder.name}_ranking.csv"

        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "file",
                    "sharpness",
                    "contrast",
                    "object_ratio",
                    "centering_score",
                    "size_score",
                    "total_score",
                ],
            )
            writer.writeheader()
            writer.writerows(ranked)

        print(f"Лучшее главное фото: {ranked[0]['file']}")

    json_path = REPORT_FOLDER / "photo_ranking_report.json"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print("Готово.")
    print(f"Общий отчёт: {json_path}")


if __name__ == "__main__":
    main()