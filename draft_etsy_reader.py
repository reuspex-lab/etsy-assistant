import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree


DRAFT_FOLDER = Path(__file__).resolve().parent.parent / "DRAFT ETSY"
READY_PHOTOS_FOLDER = DRAFT_FOLDER / "ready_photos"
DOWNLOADS_FOLDER = Path.home() / "Downloads"
VALID_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
VALID_VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".avi", ".mpeg", ".mpg", ".3gp", ".flv"}


def find_latest_video(folder):
    if not folder.exists():
        return None

    videos = [
        path for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in VALID_VIDEO_EXTENSIONS
    ]

    if not videos:
        return None

    return max(videos, key=lambda path: path.stat().st_mtime)


def read_docx_text(path):
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml")

    root = ElementTree.fromstring(xml)
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs = []

    for paragraph in root.findall(".//w:p", namespace):
        text_parts = [node.text for node in paragraph.findall(".//w:t", namespace) if node.text]

        if text_parts:
            paragraphs.append("".join(text_parts))

    return "\n".join(paragraphs).strip()


def compact_text(value):
    return " ".join(str(value or "").split())



def find_first(text, patterns):
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)

        if match:
            return compact_text(match.group(1).strip(" ,.;:-"))

    return ""


def extract_price(text):
    patterns = [
        r"(?:price|cost)\s*[:=\-]?\s*(?:usd|eur|ils|\$|в‚¬|в‚Є)?\s*([0-9]+(?:[.,][0-9]{1,2})?)",
        r"(?:usd|\$)\s*([0-9]+(?:[.,][0-9]{1,2})?)",
        r"([0-9]+(?:[.,][0-9]{1,2})?)\s*(?:usd|dollars|\$)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)

        if match:
            return match.group(1).replace(",", ".")

    return ""


def extract_quantity(text):
    patterns = [
        r"(?:quantity|qty)\s*(?:[:=\-\u2013\u2014]\s*)?([0-9]+)\s*(?:piece|pieces|pcs|pc)?\b",
        r"\b([0-9]+)\s*(?:piece|pieces|pcs|pc)\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)

        if match:
            return match.group(1)

    if re.search(r"\bone\s+(?:piece|pieces|pcs|pc)\b", text, flags=re.IGNORECASE):
        return "1"

    return ""


def detect_name(text):
    lower = text.lower()

    if "teapot" in lower or "tea pot" in lower:
        return "Teapot"

    if "chawan" in lower:
        return "Chawan Cup"

    if "tea cup" in lower or ("tea" in lower and "cup" in lower):
        return "Tea Cup"

    if "cup" in lower:
        return "Ceramic Cup"

    if "vase" in lower:
        return "Ceramic Vase"

    if "sculpture" in lower:
        return "Ceramic Sculpture"

    if "ceramic object" in lower or "art object" in lower:
        return "Ceramic Art Object"

    return "Ceramic Artwork"


def split_colors(color):
    color = compact_text(color).lower()

    if not color:
        return "", ""

    parts = re.split(r"\s+and\s+|/|,|\+", color)
    parts = [compact_text(part) for part in parts if compact_text(part)]

    if not parts:
        return color, ""

    return parts[0], parts[1] if len(parts) > 1 else ""


def detect_who_made(text):
    lower = text.lower()

    if "i made" in lower or "made by me" in lower or "handmade" in lower:
        return "i_did"

    if "collective" in lower:
        return "collective"

    if "someone else" in lower:
        return "someone_else"

    return "i_did"


def detect_when_made(text):
    match = re.search(r"\b(20[0-9]{2}|19[0-9]{2})\b", text)

    if not match:
        return ""

    year = int(match.group(1))

    if 2020 <= year <= 2026:
        return "2020_2026"

    if 2010 <= year <= 2019:
        return "2010_2019"

    if 2000 <= year <= 2009:
        return "2000_2009"

    return "before_2000"


def detect_item_type(text):
    lower = text.lower()

    if "finished product" in lower or "physical item" in lower or "finished item" in lower:
        return "physical"

    return ""


def extract_dimension_cm(text, labels):
    pattern = r"\b(?:" + "|".join(labels) + r")[\s\-:]*([0-9]+(?:[.,][0-9]+)?)\s*cm\b"
    match = re.search(pattern, text, flags=re.IGNORECASE)

    if match:
        return match.group(1).replace(",", ".")

    return ""


def extract_dimensions_cm(text):
    return {
        "height_cm": extract_dimension_cm(text, ["height", "h"]),
        "width_cm": extract_dimension_cm(text, ["width", "w"]),
        "depth_cm": extract_dimension_cm(text, ["depth", "diameter", "d"]),
    }


def extract_volume_ml(text):
    match = re.search(
        r"\b(?:capacity|volume)[\s\-:]*([0-9]+(?:[.,][0-9]+)?)\s*(ml|l|litre|liter|litres|liters)\b",
        text,
        flags=re.IGNORECASE,
    )

    if not match:
        return ""

    value = float(match.group(1).replace(",", "."))

    if match.group(2).lower() != "ml":
        value *= 1000

    return str(int(value)) if value == int(value) else str(value)


def parse_docx_product(text):
    material = find_first(text, [r"material\s*[:=\-]\s*([^,\n]+)", r"\b(wabi sabi clay|stoneware|ceramic|clay|porcelain)\b"])
    firing = find_first(text, [r"(wood firing|wood fired|electric firing|gas firing|raku firing)"])
    dimensions = find_first(text, [r"([0-9]+(?:[.,][0-9]+)?\s*(?:litre|liter|l|ml|cm|inch|inches))"])
    dimensions_cm = extract_dimensions_cm(text)
    color = find_first(text, [r"color\s*[:=\-]\s*([^,\n]+)", r"\b(white and beige|white|beige|brown|black|blue|green|gray|grey|cream|earthy)\b"])
    primary_color, secondary_color = split_colors(color)

    return {
        "name": detect_name(text),
        "material": material,
        "dimensions": dimensions,
        "height_cm": dimensions_cm["height_cm"],
        "width_cm": dimensions_cm["width_cm"],
        "depth_cm": dimensions_cm["depth_cm"],
        "volume_ml": extract_volume_ml(text),
        "weight": "",
        "color": color,
        "primary_color": primary_color,
        "secondary_color": secondary_color,
        "price": extract_price(text),
        "quantity": extract_quantity(text),
        "firing_type": firing,
        "important_notes": compact_text(text),
        "who_made": detect_who_made(text),
        "when_made": detect_when_made(text),
        "item_type": detect_item_type(text),
    }


def find_draft_inputs():
    warnings = []

    if not DRAFT_FOLDER.exists():
        raise FileNotFoundError(f"Missing folder: {DRAFT_FOLDER}")

    photos = sorted(
        path for path in DRAFT_FOLDER.iterdir()
        if path.is_file() and path.suffix.lower() in VALID_IMAGE_EXTENSIONS
    )
    docx_files = sorted(path for path in DRAFT_FOLDER.iterdir() if path.is_file() and path.suffix.lower() == ".docx")
    video_files = sorted(
        path for path in DRAFT_FOLDER.iterdir()
        if path.is_file() and path.suffix.lower() in VALID_VIDEO_EXTENSIONS
    )

    if len(photos) != 8:
        warnings.append(f"Expected exactly 8 photos, found {len(photos)}")

    if len(docx_files) != 1:
        warnings.append(f"Expected exactly 1 .docx file, found {len(docx_files)}")

    if len(video_files) > 1:
        warnings.append(f"Expected at most 1 video file, found {len(video_files)}; using {video_files[0].name}")

    video_path = video_files[0] if video_files else None

    if video_path is None:
        fallback_video = find_latest_video(DOWNLOADS_FOLDER)

        if fallback_video is not None:
            video_path = fallback_video
            warnings.append(f"No video in DRAFT ETSY folder; using latest video from Downloads: {fallback_video.name}")

    if not docx_files:
        raise FileNotFoundError("Missing .docx product file in Desktop/DRAFT ETSY")

    text = read_docx_text(docx_files[0])

    if not text:
        warnings.append("Word file is empty")

    product = parse_docx_product(text)

    for field in ["name", "material", "price", "quantity", "who_made", "when_made", "item_type"]:
        if not product.get(field):
            warnings.append(f"Missing required field from Word file: {field}")

    return {
        "product_id": "desktop_draft_etsy",
        "product_folder": str(DRAFT_FOLDER),
        "product_info_path": str(docx_files[0]),
        "photos_folder": str(DRAFT_FOLDER),
        "ready_photos_folder": str(READY_PHOTOS_FOLDER),
        "product": product,
        "photos": [str(photo) for photo in photos],
        "video": str(video_path) if video_path else "",
        "warnings": warnings,
        "source_text": text,
    }


def main():
    report = find_draft_inputs()
    print(f"Product folder: {report['product_folder']}")
    print(f"Photos: {len(report['photos'])}")
    print(f"Video: {report['video'] or 'none'}")
    print(f"Word file: {report['product_info_path']}")
    print("Warnings:")
    for warning in report["warnings"]:
        print(f"- {warning}")


if __name__ == "__main__":
    main()


