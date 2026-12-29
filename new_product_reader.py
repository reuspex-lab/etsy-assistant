from pathlib import Path
from pprint import pprint


INPUT_ROOT = Path("INPUT_PRODUCTS")
INFO_FILE_NAME = "product_info.txt"
PHOTOS_FOLDER_NAME = "photos"

VALID_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

NORMALIZED_FIELDS = [
    "name",
    "material",
    "dimensions",
    "weight",
    "color",
    "price",
    "quantity",
    "firing_type",
    "important_notes",
]

REQUIRED_FIELDS = ["name", "material", "price", "quantity"]

FIELD_ALIASES = {
    "name": "name",
    "product name": "name",
    "title": "name",
    "название": "name",
    "название изделия": "name",
    "имя": "name",
    "material": "material",
    "materials": "material",
    "материал": "material",
    "материалы": "material",
    "dimensions": "dimensions",
    "dimension": "dimensions",
    "size": "dimensions",
    "sizes": "dimensions",
    "размер": "dimensions",
    "размеры": "dimensions",
    "weight": "weight",
    "вес": "weight",
    "color": "color",
    "colour": "color",
    "цвет": "color",
    "price": "price",
    "цена": "price",
    "quantity": "quantity",
    "qty": "quantity",
    "количество": "quantity",
    "firing_type": "firing_type",
    "firing type": "firing_type",
    "firing": "firing_type",
    "тип обжига": "firing_type",
    "обжиг": "firing_type",
    "important_notes": "important_notes",
    "important notes": "important_notes",
    "notes": "important_notes",
    "note": "important_notes",
    "важные заметки": "important_notes",
    "заметки": "important_notes",
}


def normalize_key(raw_key):
    """Convert a product_info field name to the internal field name."""
    key = raw_key.strip().lower()
    key = key.replace("-", " ")
    key = key.replace("_", " ")
    key = " ".join(key.split())
    return FIELD_ALIASES.get(key)


def split_info_line(line):
    """Return a key/value pair from a line such as 'name: bowl'."""
    if ":" in line:
        key, value = line.split(":", 1)
        return key.strip(), value.strip()

    if "=" in line:
        key, value = line.split("=", 1)
        return key.strip(), value.strip()

    return None, None


def empty_product_data():
    return {field: "" for field in NORMALIZED_FIELDS}


def parse_product_info(info_path):
    """Read product_info.txt and return normalized product data plus warnings."""
    product = empty_product_data()
    warnings = []
    current_field = None

    try:
        lines = info_path.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError:
        lines = info_path.read_text(encoding="utf-8", errors="replace").splitlines()

    for line_number, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()

        if not line or line.startswith("#"):
            continue

        raw_key, value = split_info_line(line)

        if raw_key is None:
            # Treat unkeyed lines after a known field as continuation text.
            if current_field:
                separator = "\n" if product[current_field] else ""
                product[current_field] += f"{separator}{line}"
            else:
                warnings.append(f"Line {line_number} ignored: {line}")
            continue

        normalized_key = normalize_key(raw_key)

        if not normalized_key:
            warnings.append(f"Unknown field on line {line_number}: {raw_key}")
            current_field = None
            continue

        if product[normalized_key] and value:
            product[normalized_key] = f"{product[normalized_key]}\n{value}"
        else:
            product[normalized_key] = value

        current_field = normalized_key

    return product, warnings


def find_product_folders(input_root=INPUT_ROOT):
    """Return product folders directly inside INPUT_PRODUCTS."""
    if not input_root.exists():
        return []

    return sorted(path for path in input_root.iterdir() if path.is_dir())


def find_photos(photos_path):
    """Return supported image files from the product photos folder."""
    if not photos_path.exists() or not photos_path.is_dir():
        return []

    photos = []

    for path in photos_path.iterdir():
        if path.is_file() and path.suffix.lower() in VALID_IMAGE_EXTENSIONS:
            photos.append(path)

    return sorted(photos)


def validate_product(product, info_path, photos_path, photos):
    """Collect non-fatal warnings for missing files, fields, or photos."""
    warnings = []

    if not info_path.exists():
        warnings.append(f"Missing {INFO_FILE_NAME}")

    if not photos_path.exists() or not photos_path.is_dir():
        warnings.append(f"Missing {PHOTOS_FOLDER_NAME}/ folder")

    for field in REQUIRED_FIELDS:
        if not product.get(field):
            warnings.append(f"Missing required field: {field}")

    if not photos:
        warnings.append("No product photos found")

    return warnings


def read_product_folder(product_folder):
    """Read one product folder and return a normalized product report."""
    info_path = product_folder / INFO_FILE_NAME
    photos_path = product_folder / PHOTOS_FOLDER_NAME

    product = empty_product_data()
    parse_warnings = []

    if info_path.exists():
        product, parse_warnings = parse_product_info(info_path)

    photos = find_photos(photos_path)
    validation_warnings = validate_product(product, info_path, photos_path, photos)

    return {
        "product_id": product_folder.name,
        "product_folder": str(product_folder),
        "product_info_path": str(info_path),
        "photos_folder": str(photos_path),
        "product": product,
        "photos": [str(photo) for photo in photos],
        "warnings": parse_warnings + validation_warnings,
    }


def read_all_products(input_root=INPUT_ROOT):
    """Read all product folders from INPUT_PRODUCTS."""
    products = []

    for product_folder in find_product_folders(input_root):
        products.append(read_product_folder(product_folder))

    return products


def print_product_report(report):
    print("=" * 70)
    print(f"PRODUCT: {report['product_id']}")
    print("=" * 70)

    print("\nParsed product_info:")
    pprint(report["product"], sort_dicts=False)

    print("\nPhotos:")
    if report["photos"]:
        for photo in report["photos"]:
            print(f"- {photo}")
    else:
        print("- none")

    print("\nWarnings:")
    if report["warnings"]:
        for warning in report["warnings"]:
            print(f"- {warning}")
    else:
        print("- none")

    print()


def main():
    if not INPUT_ROOT.exists():
        print("INPUT_PRODUCTS folder not found")
        return

    products = read_all_products(INPUT_ROOT)

    if not products:
        print("No product folders found in INPUT_PRODUCTS")
        return

    print(f"Found products: {len(products)}")
    print()

    for report in products:
        print_product_report(report)


if __name__ == "__main__":
    main()
