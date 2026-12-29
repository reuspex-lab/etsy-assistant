import os
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()

PROJECT_ROOT = Path(".")
OUTPUT_FILE = Path("photo_style_rules.txt")

SEARCH_WORDS = [
    "photo",
    "photos",
    "image",
    "images",
    "competitor",
    "competitors",
    "analysis",
    "audit",
    "style",
    "etsy",
    "visual",
    "listing",
]


def find_analysis_files():
    files = []

    for path in PROJECT_ROOT.rglob("*"):
        if not path.is_file():
            continue

        if path.suffix.lower() not in [".txt", ".json", ".csv", ".md"]:
            continue

        name = path.name.lower()

        if any(word in name for word in SEARCH_WORDS):
            files.append(path)

    return files


def read_file_safe(path):
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""


def build_photo_style_rules(files):
    content_parts = []

    for file in files:
        text = read_file_safe(file)
        if text.strip():
            content_parts.append(f"\n\n===== FILE: {file} =====\n{text[:5000]}")

    combined_text = "\n".join(content_parts)

    rules = f"""
PHOTO STYLE RULES FOR ETSY STORE
================================

SOURCE FILES FOUND:
{chr(10).join(str(f) for f in files)}

MAIN VISUAL GOAL
----------------
Create a unified premium visual style for Gennady Dvorkin ceramic artworks on Etsy.

The shop should look:
- artistic
- calm
- premium
- handmade
- gallery-level
- warm
- minimalistic
- not cheap
- not overloaded

BASE PHOTO RULES
----------------
1. Main product photo:
   - object centered
   - clean background
   - soft natural shadow
   - square format
   - strong visibility in Etsy thumbnail
   - no visual noise

2. Background:
   - warm off-white
   - light beige
   - soft grey
   - natural stone / plaster texture
   - no aggressive colors
   - no busy patterns

3. Composition:
   - object should occupy 70–85% of the image
   - enough empty space around the object
   - no cropped edges
   - strong silhouette

4. Lighting:
   - soft side light
   - no harsh flash
   - no dark shadows
   - preserve ceramic texture

5. Brand style:
   - wabi-sabi
   - Japanese tea ceremony atmosphere
   - handmade ceramic art
   - gallery minimalism
   - quiet luxury

6. Etsy conversion logic:
   - first photo must be clear and clickable
   - second photo may show atmosphere
   - third photo may show scale
   - fourth photo may show texture/detail
   - fifth photo may show lifestyle/interior

PHOTO TYPES
-----------
For each listing we should create:

1. main_preview.png
   Clean main Etsy image.

2. detail_texture.png
   Close-up texture/detail.

3. lifestyle_scene.png
   Interior / tea ceremony / gallery atmosphere.

4. scale_context.png
   Object with hand/table/cup context if available.

5. social_square.png
   Instagram/Pinterest-ready square image.

NEXT PROGRAM STEP
-----------------
The next script should take:

etsy_photos_fixed
→ apply these style rules
→ create styled Etsy-ready photos
→ save into etsy_photos_styled

RAW ANALYSIS CONTENT
--------------------
{combined_text[:20000]}
"""

    OUTPUT_FILE.write_text(rules, encoding="utf-8")
    print(f"Создан файл: {OUTPUT_FILE}")


def main():
    print("Ищем файлы анализа фото и конкурентов...")

    files = find_analysis_files()

    print(f"Найдено файлов анализа: {len(files)}")

    for file in files:
        print("-", file)

    build_photo_style_rules(files)

    print("Готово. Базовые правила визуального стиля созданы.")


if __name__ == "__main__":
    main()