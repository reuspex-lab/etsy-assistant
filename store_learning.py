import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

import requests


BASE_URL = "https://api.etsy.com/v3/application"
TOKEN_FILE = Path("etsy_token.json")
ENV_FILE = Path(".env")
DESKTOP_DRAFT_RESULT_FILE = Path.home() / "Desktop" / "DRAFT ETSY" / "etsy_draft_result.json"
MIN_ACTIVE_LISTINGS_TO_ANALYZE = 20
MAX_ACTIVE_LISTINGS_TO_ANALYZE = 30
ANALOG_LIMIT = 8
TAXONOMY_OVERRIDES = {"teapots": 1932}


def load_env_file(path=ENV_FILE):
    values = {}

    if not path.exists():
        return values

    for raw_line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")

    return values


def get_env(name, env_values):
    return os.getenv(name) or env_values.get(name, "")


def refresh_token():
    script = Path("refresh_etsy_token.py")

    if not script.exists():
        return ["refresh_etsy_token.py not found"]

    result = subprocess.run(
        [sys.executable, str(script)],
        text=True,
        capture_output=True,
    )

    if result.returncode != 0:
        return [f"Token refresh failed: {result.stdout} {result.stderr}".strip()]

    return []


def load_token():
    with open(TOKEN_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_headers(env_values=None):
    env_values = env_values or load_env_file()
    token = load_token()
    api_key = get_env("ETSY_API_KEY", env_values).strip()
    shared_secret = get_env("ETSY_SHARED_SECRET", env_values).strip()

    if not api_key or not shared_secret:
        raise RuntimeError("Missing ETSY_API_KEY or ETSY_SHARED_SECRET in .env")

    return {
        "x-api-key": f"{api_key}:{shared_secret}",
        "Authorization": f"Bearer {token['access_token']}",
    }


def request_json(method, url, headers, **kwargs):
    response = requests.request(method, url, headers=headers, timeout=60, **kwargs)

    try:
        body = response.json()
    except Exception:
        body = {"raw": response.text}

    if response.status_code >= 400:
        raise RuntimeError(f"Etsy API {method} {url} failed: HTTP {response.status_code}: {body}")

    return body


def get_shop_id(headers, env_values=None):
    env_values = env_values or load_env_file()
    shop_id = get_env("SHOP_ID", env_values).strip()

    if shop_id:
        return shop_id

    shop_name = get_env("SHOP_NAME", env_values).strip()

    if not shop_name:
        raise RuntimeError("Missing SHOP_ID or SHOP_NAME in .env")

    data = request_json("GET", f"{BASE_URL}/shops?shop_name={shop_name}", headers)
    results = data.get("results", [])

    if not results:
        raise RuntimeError(f"Could not find Etsy shop by SHOP_NAME={shop_name}")

    return str(results[0]["shop_id"])


def compact_text(value):
    return " ".join(str(value or "").split())


def load_excluded_listing_ids():
    excluded = set()

    if not DESKTOP_DRAFT_RESULT_FILE.exists():
        return excluded

    try:
        data = json.loads(DESKTOP_DRAFT_RESULT_FILE.read_text(encoding="utf-8"))
    except Exception:
        return excluded

    listing_id = data.get("listing_id")

    if listing_id:
        excluded.add(int(listing_id))

    draft_response = data.get("draft_response") or {}
    listing_id = draft_response.get("listing_id")

    if listing_id:
        excluded.add(int(listing_id))

    return excluded


def get_shop_draft_listing_ids(headers, shop_id):
    try:
        data = request_json("GET", f"{BASE_URL}/shops/{shop_id}/listings/draft?limit=100", headers)
    except Exception:
        return set()

    results = data.get("results", [])
    ids = set()

    for listing in results:
        listing_id = listing.get("listing_id")

        if listing_id:
            ids.add(int(listing_id))

    return ids


def listing_terms(product):
    text = " ".join(str(value or "") for value in product.values()).lower()
    terms = []

    if "teapot" in text or "tea pot" in text:
        terms.extend(["teapot", "kettle"])
    elif "chawan" in text:
        terms.extend(["chawan", "tea", "cup", "matcha", "bowl"])
    elif "cup" in text:
        terms.extend(["cup", "tea", "ceramic"])
    elif "vase" in text:
        terms.extend(["vase", "ceramic"])
    elif "sculpture" in text or "object" in text:
        terms.extend(["ceramic", "art", "object", "sculpture"])
    else:
        terms.extend(["ceramic", "handmade"])

    return terms


def detect_product_family(product):
    text = " ".join(str(value or "") for value in product.values()).lower()

    if "teapot" in text or "tea pot" in text:
        return "teapots"

    if "chawan" in text or "tea cup" in text or "cup" in text or "matcha" in text:
        return "cups"

    if "vase" in text:
        return "vases"

    if "sculpture" in text or "object" in text:
        return "fine_art_ceramics"

    return "ceramics"


def listing_score(listing, product):
    title = compact_text(listing.get("title")).lower()
    terms = listing_terms(product)
    return sum(1 for term in terms if term in title)


def get_listing_details(headers, listing_id):
    return request_json("GET", f"{BASE_URL}/listings/{listing_id}", headers)


def get_listing_properties(headers, shop_id, listing_id):
    try:
        data = request_json("GET", f"{BASE_URL}/shops/{shop_id}/listings/{listing_id}/properties", headers)
    except Exception:
        return []

    return data.get("results", data if isinstance(data, list) else [])


def get_listing_images(headers, listing_id):
    try:
        data = request_json("GET", f"{BASE_URL}/listings/{listing_id}/images", headers)
    except Exception:
        return []

    return data.get("results", [])


def learn_from_store(product_report, min_active=MIN_ACTIVE_LISTINGS_TO_ANALYZE, max_active=MAX_ACTIVE_LISTINGS_TO_ANALYZE):
    env_values = load_env_file()
    refresh_warnings = refresh_token()
    headers = get_headers(env_values)
    shop_id = get_shop_id(headers, env_values)
    product = product_report["product"]
    excluded_listing_ids = load_excluded_listing_ids() | get_shop_draft_listing_ids(headers, shop_id)
    data = request_json("GET", f"{BASE_URL}/shops/{shop_id}/listings/active?limit=100", headers)
    listings = data.get("results", [])
    active_to_analyze = listings[:max_active]

    if len(active_to_analyze) < min_active and len(listings) >= min_active:
        active_to_analyze = listings[:min_active]

    if len(active_to_analyze) < min_active:
        raise RuntimeError(
            f"Store Learning requires at least {min_active} active listings to analyze; found {len(active_to_analyze)}"
        )

    scored = sorted(
        ((listing_score(listing, product), listing) for listing in active_to_analyze),
        key=lambda item: item[0],
        reverse=True,
    )

    if not any(score > 0 for score, _ in scored):
        outside_window = [(listing_score(listing, product), listing) for listing in listings[len(active_to_analyze):]]
        scored.extend(sorted(
            (item for item in outside_window if item[0] > 0),
            key=lambda item: item[0],
            reverse=True,
        ))

    all_samples = []
    samples = []
    product_family = detect_product_family(product)

    for score, listing in scored:
        listing_id = listing.get("listing_id")

        if listing_id and int(listing_id) in excluded_listing_ids:
            continue

        details = get_listing_details(headers, listing_id)
        state = details.get("state") or listing.get("state")

        if state and state != "active":
            continue

        sample = {
            "listing_id": listing_id,
            "score": score,
            "product_family": product_family,
            "state": state,
            "title": details.get("title") or listing.get("title"),
            "description": details.get("description") or listing.get("description"),
            "tags": details.get("tags") or listing.get("tags") or [],
            "materials": details.get("materials") or listing.get("materials") or [],
            "taxonomy_id": details.get("taxonomy_id") or listing.get("taxonomy_id"),
            "shipping_profile_id": details.get("shipping_profile_id") or listing.get("shipping_profile_id"),
            "readiness_state_id": details.get("readiness_state_id") or listing.get("readiness_state_id"),
            "should_auto_renew": details.get("should_auto_renew", listing.get("should_auto_renew")),
            "properties": get_listing_properties(headers, shop_id, listing_id),
            "images": get_listing_images(headers, listing_id),
        }
        all_samples.append(sample)

        if score > 0 and len(samples) < ANALOG_LIMIT:
            samples.append(sample)

    if not samples:
        raise RuntimeError("Store Learning did not find analogous active listings")

    category_materials = []
    category_properties = []

    for sample in samples:
        category_materials.extend(sample.get("materials", []))
        category_properties.extend(sample.get("properties", []))

    taxonomy_votes = Counter(
        sample.get("taxonomy_id") for sample in samples if sample.get("taxonomy_id")
    )
    majority_taxonomy_id = samples[0].get("taxonomy_id")

    if taxonomy_votes:
        top_count = max(taxonomy_votes.values())
        top_taxonomy_ids = [tid for tid, count in taxonomy_votes.items() if count == top_count]

        if samples[0].get("taxonomy_id") not in top_taxonomy_ids:
            majority_taxonomy_id = top_taxonomy_ids[0]

    majority_taxonomy_id = TAXONOMY_OVERRIDES.get(product_family, majority_taxonomy_id)

    return {
        "shop_id": shop_id,
        "headers": headers,
        "warnings": refresh_warnings,
        "active_listings_analyzed": len(all_samples),
        "minimum_required_active_listings": min_active,
        "all_samples": all_samples,
        "samples": samples,
        "sample_listing_ids": [sample["listing_id"] for sample in samples],
        "sample_titles": [sample["title"] for sample in samples],
        "taxonomy_id": majority_taxonomy_id,
        "shipping_profile_id": samples[0].get("shipping_profile_id"),
        "readiness_state_id": samples[0].get("readiness_state_id"),
        "should_auto_renew": samples[0].get("should_auto_renew"),
        "category_materials": category_materials,
        "category_properties": category_properties,
        "product_family": product_family,
    }
