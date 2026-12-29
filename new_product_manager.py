import json
from pathlib import Path

from etsy_draft_service import (
    build_draft_preview_for_product,
    load_optional_etsy_config,
)
from new_product_content import (
    generate_product_content,
    load_shop_memory,
    save_generated_content,
)
from new_product_photo_flow import process_product_photos
from new_product_reader import read_all_products


STATUS_FILE_NAME = "status.json"
PRODUCT_REPORT_FILE_NAME = "product_report.md"


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def product_has_warning(product_report, text):
    return any(text in warning for warning in product_report.get("warnings", []))


def build_initial_status(product_report):
    return {
        "product_id": product_report["product_id"],
        "dry_run_only": True,
        "steps": {
            "info_parsed": not product_has_warning(product_report, "Missing product_info.txt"),
            "photos_checked": bool(product_report.get("photos")),
            "photo_flow_done": False,
            "content_generated": False,
            "draft_preview_created": False,
            "report_saved": False,
        },
        "warnings": list(product_report.get("warnings", [])),
    }


def append_warning(status, warning):
    if warning and warning not in status["warnings"]:
        status["warnings"].append(warning)


def write_status(product_folder, status):
    status_path = product_folder / STATUS_FILE_NAME
    save_json(status_path, status)
    return status_path


def write_product_report(product_folder, product_report, status, content=None, draft_report=None):
    report_path = product_folder / PRODUCT_REPORT_FILE_NAME

    product = product_report.get("product", {})
    content = content or {}
    draft_report = draft_report or {}

    lines = [
        f"# Product Report: {product_report['product_id']}",
        "",
        "## Dry Run Status",
        "",
        "| Step | Done |",
        "| --- | --- |",
    ]

    for step, done in status["steps"].items():
        lines.append(f"| {step} | {done} |")

    lines.extend([
        "",
        "## Product Info",
        "",
    ])

    for key, value in product.items():
        lines.append(f"- {key}: {value}")

    lines.extend([
        "",
        "## Photos",
        "",
    ])

    if product_report.get("photos"):
        for photo in product_report["photos"]:
            lines.append(f"- {photo}")
    else:
        lines.append("- none")

    lines.extend([
        "",
        "## Generated Content",
        "",
        f"- title: {content.get('title', '')}",
        f"- tags: {', '.join(content.get('tags', [])) if content.get('tags') else ''}",
        f"- materials: {', '.join(content.get('materials', [])) if content.get('materials') else ''}",
        "",
        "### Description",
        "",
        content.get("description", ""),
        "",
        "## Draft Preview",
        "",
        f"- can_create_draft: {draft_report.get('can_create_draft', False)}",
        f"- dry_run_only: {draft_report.get('dry_run_only', True)}",
        "",
        "## Warnings",
        "",
    ])

    if status["warnings"]:
        for warning in status["warnings"]:
            lines.append(f"- {warning}")
    else:
        lines.append("- none")

    lines.extend([
        "",
        "## Safety",
        "",
        "- Etsy API was not called.",
        "- Draft Listing was not created.",
        "- Photos were not uploaded.",
        "- Existing shop files were not changed.",
    ])

    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def run_product_pipeline(product_report, shop_memory, memory_warnings, etsy_config, config_warnings):
    product_folder = Path(product_report["product_folder"])
    status = build_initial_status(product_report)
    content = None
    draft_report = None

    for warning in memory_warnings + config_warnings:
        append_warning(status, warning)

    try:
        process_product_photos(product_report)
        status["steps"]["photo_flow_done"] = True
    except Exception as error:
        append_warning(status, f"Photo flow failed: {error}")

    try:
        content = generate_product_content(product_report, shop_memory, memory_warnings)
        save_generated_content(product_report, content)
        status["steps"]["content_generated"] = True
        for warning in content.get("warnings", []):
            append_warning(status, warning)
    except Exception as error:
        append_warning(status, f"Content generation failed: {error}")

    try:
        _, _, draft_report = build_draft_preview_for_product(
            product_report,
            etsy_config,
            config_warnings,
        )
        status["steps"]["draft_preview_created"] = True
        for warning in draft_report.get("warnings", []):
            append_warning(status, warning)
    except Exception as error:
        append_warning(status, f"Draft preview failed: {error}")

    try:
        write_product_report(product_folder, product_report, status, content, draft_report)
        status["steps"]["report_saved"] = True
    except Exception as error:
        append_warning(status, f"Product report failed: {error}")

    status_path = write_status(product_folder, status)

    return status_path, status


def main():
    products = read_all_products()

    if not products:
        print("No products found for New Product Manager")
        return

    shop_memory, memory_warnings = load_shop_memory()
    etsy_config, config_warnings = load_optional_etsy_config()

    print(f"Found products: {len(products)}")
    print()

    for product_report in products:
        status_path, status = run_product_pipeline(
            product_report,
            shop_memory,
            memory_warnings,
            etsy_config,
            config_warnings,
        )

        print("=" * 70)
        print(f"PRODUCT: {product_report['product_id']}")
        print("=" * 70)
        print(f"Status saved: {status_path}")
        print("Steps:")
        for step, done in status["steps"].items():
            print(f"- {step}: {done}")

        print("Warnings:")
        if status["warnings"]:
            for warning in status["warnings"]:
                print(f"- {warning}")
        else:
            print("- none")

        print()


if __name__ == "__main__":
    main()
