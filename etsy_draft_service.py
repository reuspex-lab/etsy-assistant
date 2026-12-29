import json
from pathlib import Path

import requests

from store_learning import BASE_URL, request_json

from new_product_reader import read_all_products


GENERATED_CONTENT_FILE = "generated_content.json"
DRAFT_PAYLOAD_PREVIEW_FILE = "draft_payload_preview.json"
DRAFT_SERVICE_REPORT_FILE = "draft_service_report.json"
OPTIONAL_CONFIG_FILE = Path("etsy_new_product_config.json")

REQUIRED_CONTENT_FIELDS = ["title", "description", "tags", "materials"]
REQUIRED_PRODUCT_FIELDS = ["price", "quantity"]
REQUIRED_ETSY_SETTINGS = [
    "taxonomy_id",
    "shipping_profile_id",
    "who_made",
    "when_made",
    "is_supply",
]


def read_json_file(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_optional_etsy_config():
    """Read optional future Etsy settings without requiring the file."""
    if not OPTIONAL_CONFIG_FILE.exists():
        return {}, [f"Optional config not found: {OPTIONAL_CONFIG_FILE}"]

    try:
        return read_json_file(OPTIONAL_CONFIG_FILE), []
    except Exception as error:
        return {}, [f"Could not read {OPTIONAL_CONFIG_FILE}: {error}"]


def value_is_present(value):
    if value is None:
        return False

    if isinstance(value, str):
        return bool(value.strip())

    if isinstance(value, (list, tuple, set, dict)):
        return bool(value)

    return True


def collect_missing_content(generated_content):
    missing = []

    for field in REQUIRED_CONTENT_FIELDS:
        if not value_is_present(generated_content.get(field)):
            missing.append(field)

    return missing


def collect_missing_product_fields(product):
    missing = []

    for field in REQUIRED_PRODUCT_FIELDS:
        if not value_is_present(product.get(field)):
            missing.append(field)

    return missing


def collect_missing_etsy_settings(config):
    missing = []

    for field in REQUIRED_ETSY_SETTINGS:
        if field not in config or not value_is_present(config.get(field)):
            missing.append(field)

    return missing


def build_draft_payload(product, generated_content, etsy_config):
    """Build a future Etsy Draft payload without sending it anywhere."""
    payload = {
        "title": generated_content.get("title", ""),
        "description": generated_content.get("description", ""),
        "price": product.get("price", ""),
        "quantity": product.get("quantity", ""),
        "tags": generated_content.get("tags", []),
        "materials": generated_content.get("materials", []),
        "taxonomy_id": etsy_config.get("taxonomy_id"),
        "shipping_profile_id": etsy_config.get("shipping_profile_id"),
        "who_made": etsy_config.get("who_made"),
        "when_made": etsy_config.get("when_made"),
        "is_supply": etsy_config.get("is_supply"),
        "state": "draft",
    }

    return payload


def value_or_missing(value, field, missing):
    if not value_is_present(value):
        missing.append(field)

    return value


def product_report_value(product_report, field, default=None):
    if value_is_present(product_report.get(field)):
        return product_report.get(field)

    product = product_report.get("product", {})

    if isinstance(product, dict) and value_is_present(product.get(field)):
        return product.get(field)

    return default


def create_draft_payload(product_report, generated_content, store_learning):
    product = product_report["product"]
    missing = []

    title = value_or_missing(generated_content.get("title"), "title", missing)
    description = value_or_missing(generated_content.get("description"), "description", missing)
    price = product_report_value(product_report, "price", 1000)
    quantity = product_report_value(product_report, "quantity", 1)
    item_type = product_report_value(product_report, "item_type", "physical")
    tags = value_or_missing(generated_content.get("tags"), "tags", missing)
    materials = value_or_missing(generated_content.get("materials"), "materials", missing)
    taxonomy_id = value_or_missing(store_learning.get("taxonomy_id"), "taxonomy_id from analogous published item", missing)
    shipping_profile_id = value_or_missing(store_learning.get("shipping_profile_id"), "shipping_profile_id from analogous published item", missing)
    readiness_state_id = value_or_missing(store_learning.get("readiness_state_id"), "readiness_state_id from analogous published item", missing)
    who_made = value_or_missing(product.get("who_made"), "who_made", missing)
    when_made = value_or_missing(product.get("when_made"), "when_made", missing)

    if item_type != "physical":
        missing.append("item_type must be physical from finished product / physical item / finished item")

    if missing:
        raise RuntimeError(f"Missing required draft fields: {', '.join(missing)}")

    return {
        "title": title,
        "description": description,
        "price": price,
        "quantity": int(quantity),
        "who_made": who_made,
        "when_made": when_made,
        "taxonomy_id": taxonomy_id,
        "shipping_profile_id": shipping_profile_id,
        "readiness_state_id": readiness_state_id,
        "type": "physical",
        "is_supply": "false",
        "should_auto_renew": str(bool(store_learning.get("should_auto_renew"))).lower(),
        "tags": ",".join(tag[:20] for tag in tags),
        "materials": ",".join(material[:20] for material in materials),
    }


def upload_draft_photo(headers, shop_id, listing_id, photo_path, rank):
    with open(photo_path, "rb") as image_file:
        response = requests.post(
            f"{BASE_URL}/shops/{shop_id}/listings/{listing_id}/images",
            headers=headers,
            files={"image": image_file},
            data={"rank": rank},
            timeout=120,
        )

    try:
        body = response.json()
    except Exception:
        body = {"raw": response.text}

    if response.status_code not in (200, 201):
        raise RuntimeError(f"Photo upload failed for {photo_path}: HTTP {response.status_code}: {body}")

    return body


def upload_draft_video(headers, shop_id, listing_id, video_path):
    video_path = Path(video_path)

    with open(video_path, "rb") as video_file:
        response = requests.post(
            f"{BASE_URL}/shops/{shop_id}/listings/{listing_id}/videos",
            headers=headers,
            files={"video": video_file},
            data={"name": video_path.name},
            timeout=300,
        )

    try:
        body = response.json()
    except Exception:
        body = {"raw": response.text}

    if response.status_code not in (200, 201):
        raise RuntimeError(f"Video upload failed for {video_path}: HTTP {response.status_code}: {body}")

    return body


def compact_text(value):
    return " ".join(str(value or "").split())


def property_name(prop):
    return compact_text(
        prop.get("display_name")
        or prop.get("property_name")
        or prop.get("name")
        or prop.get("property_id")
    ).lower()


def property_value_ids(prop):
    ids = []

    for key in ["value_ids", "selected_value_ids"]:
        raw = prop.get(key)

        if isinstance(raw, list):
            ids.extend(raw)
        elif raw:
            ids.append(raw)

    return ids


def find_learned_property(store_learning, name_parts):
    for prop in store_learning.get("category_properties", []):
        name = property_name(prop)

        if all(part in name for part in name_parts):
            return prop

    for sample in store_learning.get("samples", []):
        for prop in sample.get("properties", []):
            name = property_name(prop)

            if all(part in name for part in name_parts):
                return prop

    return None


def get_taxonomy_properties(headers, taxonomy_id):
    try:
        data = request_json(
            "GET",
            f"{BASE_URL}/seller-taxonomy/nodes/{taxonomy_id}/properties",
            headers,
        )
    except Exception:
        return []

    return data.get("results", data if isinstance(data, list) else [])


def property_possible_values(prop):
    values = []

    for key in ["possible_values", "values"]:
        raw = prop.get(key)

        if isinstance(raw, list):
            values.extend(raw)

    return values


def match_possible_value_id(prop, value):
    value = compact_text(value).lower()

    if not value:
        return None

    for possible in property_possible_values(prop):
        if not isinstance(possible, dict):
            continue

        possible_id = possible.get("value_id") or possible.get("id")
        possible_name = compact_text(possible.get("name") or possible.get("display_name") or possible.get("value")).lower()

        if possible_id and possible_name and (possible_name == value or value in possible_name or possible_name in value):
            return possible_id

    return None


def find_taxonomy_property(taxonomy_properties, name_parts):
    for prop in taxonomy_properties:
        name = property_name(prop)

        if all(part in name for part in name_parts):
            return prop

    return None


def find_scale_id(prop, unit_name="Centimeters"):
    for scale in prop.get("scales") or []:
        name = compact_text(scale.get("display_name") or scale.get("name")).lower()

        if name == unit_name.lower():
            return scale.get("scale_id")

    return None


def update_draft_property(headers, shop_id, listing_id, prop, values, unit_name="Centimeters"):
    property_id = prop.get("property_id")
    values = [compact_text(value) for value in values if compact_text(value)]

    if not property_id or not values:
        return {
            "status": "skipped",
            "property": property_name(prop),
            "reason": "missing property_id or values",
            "values": values,
        }

    value_ids = [match_possible_value_id(prop, value) for value in values]
    value_ids = [value_id for value_id in value_ids if value_id]

    # Etsy requires both value_ids and values on every request, even when one is empty.
    payload = {
        "value_ids": ",".join(str(value_id) for value_id in value_ids),
        "values": ",".join(values),
    }

    scale_id = find_scale_id(prop, unit_name)

    if scale_id:
        payload["scale_id"] = scale_id

    response = requests.put(
        f"{BASE_URL}/shops/{shop_id}/listings/{listing_id}/properties/{property_id}",
        headers=headers,
        data=payload,
        timeout=60,
    )

    try:
        body = response.json()
    except Exception:
        body = {"raw": response.text}

    if response.status_code >= 400:
        return {
            "status": "failed",
            "property_id": property_id,
            "property": property_name(prop),
            "values": values,
            "http_status": response.status_code,
            "response": body,
        }

    return {
        "status": "applied",
        "property_id": property_id,
        "property": property_name(prop),
        "values": values,
        "response": body,
    }


def apply_draft_attributes(headers, shop_id, listing_id, product, store_learning):
    taxonomy_properties = get_taxonomy_properties(headers, store_learning.get("taxonomy_id"))
    requested = [
        (["primary", "color"], [product.get("primary_color")], "Centimeters"),
        (["secondary", "color"], [product.get("secondary_color")], "Centimeters"),
        (["height"], [product.get("height_cm")], "Centimeters"),
        (["width"], [product.get("width_cm")], "Centimeters"),
        (["depth"], [product.get("depth_cm")], "Centimeters"),
        (["capacity"], [product.get("volume_ml")], "Milliliters"),
    ]
    results = []

    for name_parts, values, unit_name in requested:
        values = [value for value in values if compact_text(value)]

        if not values:
            continue

        prop = find_taxonomy_property(taxonomy_properties, name_parts) or find_learned_property(store_learning, name_parts)

        if not prop:
            results.append({
                "status": "skipped",
                "property": " ".join(name_parts),
                "values": values,
                "reason": "matching property was not found in analogous published listings",
            })
            continue

        results.append(update_draft_property(headers, shop_id, listing_id, prop, values, unit_name))

    return results


def create_draft_from_product(product_report, generated_content, store_learning, ready_photos, ready_video=None):
    headers = store_learning["headers"]
    shop_id = store_learning["shop_id"]
    payload = create_draft_payload(product_report, generated_content, store_learning)

    # Валидация полей перед отправкой
    if "shop_section_name" in payload and len(payload["shop_section_name"]) > 20:
        payload["shop_section_name"] = payload["shop_section_name"][:17] + "..."
    if "title" in payload and len(payload["title"]) > 140:
        payload["title"] = payload["title"][:137] + "..."

    draft = request_json(
        "POST",
        f"{BASE_URL}/shops/{shop_id}/listings?legacy=false",
        headers,
        data=payload,
    )
    listing_id = draft.get("listing_id")

    if not listing_id:
        raise RuntimeError(f"Etsy did not return listing_id for draft: {draft}")

    attribute_results = apply_draft_attributes(headers, shop_id, listing_id, product_report["product"], store_learning)
    uploaded_photos = []

    for rank, photo_path in enumerate(ready_photos, start=1):
        uploaded_photos.append(upload_draft_photo(headers, shop_id, listing_id, photo_path, rank))

    uploaded_video = None
    video_warning = None

    if ready_video:
        try:
            uploaded_video = upload_draft_video(headers, shop_id, listing_id, ready_video)
        except Exception as error:
            video_warning = str(error)

    return {
        "status": "success",
        "listing_id": listing_id,
        "listing_url": f"https://www.etsy.com/listing/{listing_id}",
        "draft_response": draft,
        "attribute_results": attribute_results,
        "uploaded_photos": uploaded_photos,
        "uploaded_video": uploaded_video,
        "video_warning": video_warning,
        "payload_sent": payload,
        "message": "DONE. Etsy Draft created. Review and publish manually.",
    }


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def build_draft_preview_for_product(product_report, etsy_config, config_warnings):
    product_folder = Path(product_report["product_folder"])
    generated_content_path = product_folder / GENERATED_CONTENT_FILE
    payload_preview_path = product_folder / DRAFT_PAYLOAD_PREVIEW_FILE
    service_report_path = product_folder / DRAFT_SERVICE_REPORT_FILE

    warnings = list(product_report.get("warnings", [])) + list(config_warnings)

    if not generated_content_path.exists():
        warnings.append(f"Missing {GENERATED_CONTENT_FILE}; skipping draft payload preview")
        report = {
            "product_id": product_report["product_id"],
            "can_create_draft": False,
            "ready_data": [],
            "missing_data": [GENERATED_CONTENT_FILE],
            "missing_etsy_settings": collect_missing_etsy_settings(etsy_config),
            "warnings": warnings,
            "prepared_payload": None,
        }
        save_json(service_report_path, report)
        return service_report_path, None, report

    try:
        generated_content = read_json_file(generated_content_path)
    except Exception as error:
        warnings.append(f"Could not read {GENERATED_CONTENT_FILE}: {error}")
        report = {
            "product_id": product_report["product_id"],
            "can_create_draft": False,
            "ready_data": [],
            "missing_data": [GENERATED_CONTENT_FILE],
            "missing_etsy_settings": collect_missing_etsy_settings(etsy_config),
            "warnings": warnings,
            "prepared_payload": None,
        }
        save_json(service_report_path, report)
        return service_report_path, None, report

    product = product_report["product"]
    payload = build_draft_payload(product, generated_content, etsy_config)

    missing_content = collect_missing_content(generated_content)
    missing_product = collect_missing_product_fields(product)
    missing_etsy_settings = collect_missing_etsy_settings(etsy_config)

    missing_data = missing_content + missing_product

    ready_data = []
    for field in REQUIRED_CONTENT_FIELDS:
        if field not in missing_content:
            ready_data.append(field)
    for field in REQUIRED_PRODUCT_FIELDS:
        if field not in missing_product:
            ready_data.append(field)

    can_create_draft = not missing_data and not missing_etsy_settings

    if missing_data:
        warnings.append(f"Missing required draft data: {', '.join(missing_data)}")

    if missing_etsy_settings:
        warnings.append(f"Missing Etsy settings: {', '.join(missing_etsy_settings)}")

    report = {
        "product_id": product_report["product_id"],
        "can_create_draft": can_create_draft,
        "dry_run_only": True,
        "ready_data": ready_data,
        "missing_data": missing_data,
        "missing_etsy_settings": missing_etsy_settings,
        "warnings": warnings,
        "prepared_payload": payload,
    }

    save_json(payload_preview_path, payload)
    save_json(service_report_path, report)

    return service_report_path, payload_preview_path, report


def main():
    products = read_all_products()

    if not products:
        print("No products found for draft preview")
        return

    etsy_config, config_warnings = load_optional_etsy_config()
    processed = 0

    for product_report in products:
        product_folder = Path(product_report["product_folder"])
        generated_content_path = product_folder / GENERATED_CONTENT_FILE

        if not generated_content_path.exists():
            report_path, _, _ = build_draft_preview_for_product(
                product_report,
                etsy_config,
                config_warnings,
            )
            print(f"Skipped {product_report['product_id']}: missing {GENERATED_CONTENT_FILE}")
            print(f"Report saved: {report_path}")
            continue

        report_path, payload_path, report = build_draft_preview_for_product(
            product_report,
            etsy_config,
            config_warnings,
        )
        processed += 1

        print("=" * 70)
        print(f"PRODUCT: {product_report['product_id']}")
        print("=" * 70)
        print(f"Draft payload preview: {payload_path}")
        print(f"Draft service report: {report_path}")
        print(f"Can create draft: {report['can_create_draft']}")

        if report["warnings"]:
            print("Warnings:")
            for warning in report["warnings"]:
                print(f"- {warning}")
        else:
            print("Warnings: none")

        print()

    if processed == 0:
        print("No products with generated_content.json found for draft preview")


if __name__ == "__main__":
    main()
