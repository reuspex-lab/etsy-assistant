from pathlib import Path
from PIL import Image, ImageFilter, ImageOps


INPUT_FOLDER = Path("etsy_photos_fixed")
OUTPUT_FOLDER = Path("etsy_photos_styled")

CANVAS_SIZE = 2000
BACKGROUND_COLOR = (238, 232, 220)  # warm gallery beige
SHADOW_OPACITY = 80
SHADOW_BLUR = 45
OBJECT_MAX_SIZE = 1550


def create_soft_shadow(image: Image.Image) -> Image.Image:
    alpha = image.split()[-1]

    shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    shadow.putalpha(alpha)

    shadow = shadow.filter(ImageFilter.GaussianBlur(SHADOW_BLUR))

    r, g, b, a = shadow.split()
    a = a.point(lambda p: min(p, SHADOW_OPACITY))
    shadow.putalpha(a)

    return shadow


def style_photo(input_path: Path, output_path: Path):
    img = Image.open(input_path).convert("RGBA")

    img.thumbnail((OBJECT_MAX_SIZE, OBJECT_MAX_SIZE), Image.LANCZOS)

    canvas = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), BACKGROUND_COLOR + (255,))

    x = (CANVAS_SIZE - img.width) // 2
    y = (CANVAS_SIZE - img.height) // 2

    shadow = create_soft_shadow(img)

    shadow_x = x + 35
    shadow_y = y + 55

    canvas.alpha_composite(shadow, (shadow_x, shadow_y))
    canvas.alpha_composite(img, (x, y))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output_path, "JPEG", quality=95)

    print(f"Создано: {output_path}")


def process_all():
    if not INPUT_FOLDER.exists():
        print(f"Папка не найдена: {INPUT_FOLDER}")
        return

    files = list(INPUT_FOLDER.rglob("*.png"))

    print(f"Найдено PNG: {len(files)}")

    for file_path in files:
        relative_path = file_path.relative_to(INPUT_FOLDER)
        output_path = OUTPUT_FOLDER / relative_path.with_suffix(".jpg")

        if output_path.exists() and output_path.stat().st_size > 0:
            print(f"Пропуск, уже готово: {output_path}")
            continue

        style_photo(file_path, output_path)

    print("Стилизация всех фото завершена.")


if __name__ == "__main__":
    process_all()