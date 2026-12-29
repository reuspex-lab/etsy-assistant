import json
import os
from pathlib import Path

from new_product_reader import read_all_products
from tag_library import get_tags


SHOP_MEMORY_FILE = Path("shop_memory") / "shop_memory.json"
OUTPUT_FILE_NAME = "generated_content.json"

MAX_TITLE_LENGTH = 140
MAX_TAGS = 13

BANNED_TITLE_STARTS = [
    "handmade",
    "japanese",
    "handmade japanese",
    "wabi sabi",
    "wabi-sabi",
    "ceramic",
    "matcha",
    "chawan",
]


def load_dotenv_file(env_path=Path(".env")):
    """Load simple KEY=VALUE lines from .env if python-dotenv is unavailable."""
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")

        if key and key not in os.environ:
            os.environ[key] = value


def load_shop_memory():
    """Read shop_memory/shop_memory.json as required context."""
    if not SHOP_MEMORY_FILE.exists():
        return {}, [f"Missing required shop memory file: {SHOP_MEMORY_FILE}"]

    try:
        with open(SHOP_MEMORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file), []
    except Exception as error:
        return {}, [f"Could not read shop memory: {error}"]


def detect_style(product):
    """Small local style detector to avoid importing modules with print side effects."""
    text = " ".join(str(product.get(field, "")) for field in product).lower()

    if "teapot" in text or "tea pot" in text:
        return "TEAPOT"

    if any(word in text for word in ["wood fired", "wood-fired", "anagama", "smoke fired", "fire texture"]):
        return "WOOD FIRED"

    if any(word in text for word in ["wabi", "rustic", "organic", "imperfect", "textured"]):
        return "WABI SABI"

    if any(word in text for word in ["minimal", "white", "clean", "simple", "modern"]):
        return "MINIMAL"

    return "UNIVERSAL"


def compact_text(value):
    return " ".join(str(value or "").split())


def clean_title(title):
    title = compact_text(title)

    if len(title) > MAX_TITLE_LENGTH:
        title = title[:MAX_TITLE_LENGTH].rstrip(" ,|-")

    return title


def starts_with_banned_word(title):
    lowered = title.strip().lower()
    return any(lowered.startswith(start) for start in BANNED_TITLE_STARTS)


def fallback_title(product, style):
    name = compact_text(product.get("name")) or "Ceramic Artwork"
    color = compact_text(product.get("color"))
    firing_type = compact_text(product.get("firing_type"))
    material = compact_text(product.get("material"))

    if firing_type:
        title = f"{firing_type.title()} {name}"
    elif color:
        title = f"{color.title()} {name}"
    elif style == "WABI SABI":
        title = f"Rustic {name}"
    elif style == "WOOD FIRED":
        title = f"Wood Fired {name}"
    elif style == "MINIMAL":
        title = f"Minimal {name}"
    elif material:
        title = f"{material.title()} {name}"
    else:
        title = name

    if starts_with_banned_word(title):
        title = f"Artisan {name}"

    suffix = " | Handmade Ceramic Art"
    if len(title) + len(suffix) <= MAX_TITLE_LENGTH:
        title = f"{title}{suffix}"

    return clean_title(title)


def fallback_description(product, shop_memory):
    name = compact_text(product.get("name")) or "This handmade ceramic piece"
    material = compact_text(product.get("material"))
    dimensions = compact_text(product.get("dimensions"))
    weight = compact_text(product.get("weight"))
    color = compact_text(product.get("color"))
    firing_type = compact_text(product.get("firing_type"))
    notes = compact_text(product.get("important_notes"))

    identity = shop_memory.get("shop_identity", {})
    artist = identity.get("artist", "the artist")

    lines = [
        f"{name} is a handmade ceramic piece created with a calm, premium studio feeling.",
        "",
        "It is designed for people who appreciate natural texture, quiet form, and the character of handmade ceramic art.",
    ]

    facts = []
    if material:
        facts.append(f"Material: {material}")
    if dimensions:
        facts.append(f"Dimensions: {dimensions}")
    if weight:
        facts.append(f"Weight: {weight}")
    if color:
        facts.append(f"Color: {color}")
    if firing_type:
        facts.append(f"Firing type: {firing_type}")

    if facts:
        lines.extend(["", "Product details:"])
        lines.extend(f"- {fact}" for fact in facts)

    if notes:
        lines.extend(["", f"Notes: {notes}"])

    lines.extend([
        "",
        f"Created by {artist}, this piece follows a handmade ceramic aesthetic inspired by natural materials, wabi-sabi character, and quiet gallery minimalism.",
    ])

    return "\n".join(lines).strip()


def normalize_tags(tags):
    cleaned = []
    seen = set()

    for tag in tags:
        tag_text = compact_text(tag).lower()

        if not tag_text or tag_text in seen:
            continue

        cleaned.append(tag_text)
        seen.add(tag_text)

        if len(cleaned) >= MAX_TAGS:
            break

    return cleaned


def fallback_tags(product, style):
    base_tags = list(get_tags(style))
    product_tags = []

    name = compact_text(product.get("name")).lower()
    material = compact_text(product.get("material")).lower()
    color = compact_text(product.get("color")).lower()
    firing_type = compact_text(product.get("firing_type")).lower()

    if name:
        product_tags.append(name[:20])
    if material:
        product_tags.append(material[:20])
    if color:
        product_tags.append(f"{color} ceramic"[:20])
    if firing_type:
        product_tags.append(firing_type[:20])

    return normalize_tags(product_tags + base_tags)


def build_materials(product):
    candidates = [
        product.get("material"),
        product.get("firing_type"),
        "handmade",
    ]

    material_text = compact_text(product.get("material")).lower()
    if "ceramic" in material_text:
        candidates.append("ceramic")
    if "stoneware" in material_text:
        candidates.append("stoneware")
    if "clay" in material_text:
        candidates.append("clay")

    return normalize_tags(candidates)


def build_recommended_attributes(product, style):
    return {
        "style": style,
        "primary_color": compact_text(product.get("color")),
        "material": compact_text(product.get("material")),
        "dimensions": compact_text(product.get("dimensions")),
        "weight": compact_text(product.get("weight")),
        "firing_type": compact_text(product.get("firing_type")),
        "product_type": compact_text(product.get("name")),
        "notes": compact_text(product.get("important_notes")),
        "etsy_api_status": "report_only_not_sent_to_etsy",
    }


def get_openai_client():
    """Return an OpenAI client only when the package and API key are available."""
    load_dotenv_file()

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None, "OPENAI_API_KEY not found; using fallback content"

    try:
        from openai import OpenAI
    except Exception as error:
        return None, f"OpenAI package unavailable; using fallback content: {error}"

    return OpenAI(api_key=api_key), None


def build_ai_prompt(product, shop_memory, style):
    """Prompt combines the best existing title, description, and tag logic."""
    return f"""
You are the Etsy content brain for CeramicArtGD, a premium handmade ceramic art shop.

Use the title strategy from the project's best title prompt:
- Create diverse, human, visually accurate Etsy titles.
- Do NOT start every title with "Handmade Japanese".
- Start with the visible character of the object when possible: color, glaze, clay texture, firing style, shape, mood, or use.
- Keep strong Etsy keywords later when relevant: handmade, ceramic, chawan, matcha bowl, tea bowl, wabi sabi, Japanese, tea ceremony, pottery.
- Use only keywords that fit the actual product type in Product data (a teapot is not a chawan, matcha bowl or tea cup: use teapot, ceramic teapot, tea pot, tea ceremony instead).
- Do not invent facts.
- Keep the title natural and premium.
- Avoid keyword stuffing.
- Maximum 140 characters.

Use the description logic from the existing Etsy SEO update flow:
- Write a new SEO optimized Etsy title.
- Write a beautiful Etsy description.
- Keep the tone warm, premium, calm, and specific.

Use tag_library style tags as a base, but make tags product-specific.

Shop memory:
{json.dumps(shop_memory, ensure_ascii=False, indent=2)}

Detected style:
{style}

Product data:
{json.dumps(product, ensure_ascii=False, indent=2)}

Return JSON only:
{{
  "title": "...",
  "description": "...",
  "tags": ["...", "..."],
  "materials": ["...", "..."],
  "recommended_attributes": {{
    "style": "...",
    "primary_color": "...",
    "material": "...",
    "dimensions": "...",
    "weight": "...",
    "firing_type": "...",
    "product_type": "..."
  }},
  "warnings": []
}}
"""


def parse_ai_json(text):
    text = text.strip()

    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:].strip()

    start = text.find("{")
    end = text.rfind("}")

    if start != -1 and end != -1 and end > start:
        text = text[start:end + 1]

    return json.loads(text)


def generate_with_openai(product, shop_memory, style):
    client, warning = get_openai_client()
    if not client:
        return None, warning

    prompt = build_ai_prompt(product, shop_memory, style)

    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        content = response.choices[0].message.content
        return parse_ai_json(content), None
    except Exception as error:
        return None, f"OpenAI generation failed; using fallback content: {error}"


def fallback_content(product, shop_memory, style):
    return {
        "title": fallback_title(product, style),
        "description": fallback_description(product, shop_memory),
        "tags": fallback_tags(product, style),
        "materials": build_materials(product),
        "recommended_attributes": build_recommended_attributes(product, style),
        "warnings": ["Generated with local fallback content"],
    }


def validate_content(content, product):
    warnings = []

    content["title"] = clean_title(content.get("title"))
    if not content["title"]:
        warnings.append("Generated title is empty")

    content["description"] = str(content.get("description", "")).strip()
    if not content["description"]:
        warnings.append("Generated description is empty")

    content["tags"] = normalize_tags(content.get("tags", []))
    if not content["tags"]:
        warnings.append("Generated tags are empty")

    content["materials"] = normalize_tags(content.get("materials", []))
    if not content["materials"]:
        content["materials"] = build_materials(product)
        warnings.append("Generated materials were empty; used product fallback materials")

    if not isinstance(content.get("recommended_attributes"), dict):
        content["recommended_attributes"] = {}
        warnings.append("Recommended attributes were not a dictionary")

    content.setdefault("warnings", [])
    content["warnings"].extend(warnings)

    return content


def generate_product_content(product_report, shop_memory, memory_warnings):
    product = product_report["product"]
    style = detect_style(product)

    content, openai_warning = generate_with_openai(product, shop_memory, style)

    if not content:
        content = fallback_content(product, shop_memory, style)

    content = validate_content(content, product)

    content["product_id"] = product_report["product_id"]
    content["source_product_info"] = product
    content["detected_style"] = style
    content["warnings"] = (
        product_report["warnings"]
        + memory_warnings
        + ([openai_warning] if openai_warning else [])
        + content.get("warnings", [])
    )

    return content


def save_generated_content(product_report, content):
    product_folder = Path(product_report["product_folder"])
    output_path = product_folder / OUTPUT_FILE_NAME

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(content, file, indent=2, ensure_ascii=False)

    return output_path


def main():
    products = read_all_products()

    if not products:
        print("No products found for content generation")
        return

    shop_memory, memory_warnings = load_shop_memory()

    print(f"Found products: {len(products)}")
    print()

    for product_report in products:
        content = generate_product_content(product_report, shop_memory, memory_warnings)
        output_path = save_generated_content(product_report, content)

        print("=" * 70)
        print(f"PRODUCT: {product_report['product_id']}")
        print("=" * 70)
        print(f"Generated content saved: {output_path}")
        print(f"Title: {content['title']}")
        print(f"Tags: {', '.join(content['tags'])}")

        print("Warnings:")
        if content["warnings"]:
            for warning in content["warnings"]:
                print(f"- {warning}")
        else:
            print("- none")

        print()


if __name__ == "__main__":
    main()
