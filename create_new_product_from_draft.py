import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from draft_etsy_reader import DRAFT_FOLDER, find_draft_inputs
from etsy_draft_service import create_draft_from_product
from new_product_content import generate_product_content, load_shop_memory, save_generated_content
from new_product_photo_flow import process_draft_product_photos
from new_product_video_flow import process_draft_product_video
from store_learning import learn_from_store


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def write_product_report(product_report, store_learning, content, photo_report, video_report, draft_result):
    report_path = DRAFT_FOLDER / "product_report.md"
    lines = [
        "# New Etsy Draft Product Report",
        "",
        f"Product folder: {product_report['product_folder']}",
        f"Word file: {product_report['product_info_path']}",
        "",
        "## Store Learning Samples",
        "",
    ]

    for listing_id, title in zip(store_learning.get("sample_listing_ids", []), store_learning.get("sample_titles", [])):
        lines.append(f"- {listing_id}: {title}")

    lines.extend([
        "",
        "## Automatically Selected Etsy Settings",
        "",
        f"- active_listings_analyzed: {store_learning.get('active_listings_analyzed')}",
        f"- product_family: {store_learning.get('product_family')}",
        f"- shipping_profile_id: {store_learning.get('shipping_profile_id')}",
        f"- taxonomy_id: {store_learning.get('taxonomy_id')}",
        f"- readiness_state_id: {store_learning.get('readiness_state_id')}",
        f"- should_auto_renew: {store_learning.get('should_auto_renew')}",
        "",
        "## Materials",
        "",
    ])

    for material in content.get("materials", []):
        lines.append(f"- {material}")

    lines.extend([
        "",
        "## Colors",
        "",
        f"- primary_color: {product_report['product'].get('primary_color', '')}",
        f"- secondary_color: {product_report['product'].get('secondary_color', '')}",
        "",
        "## Attributes",
        "",
    ])

    for item in draft_result.get("attribute_results", []):
        lines.append(f"- {item}")

    lines.extend([
        "",
        "## Photos",
        "",
    ])

    for item in photo_report.get("gallery_order", []):
        lines.append(f"- rank {item['rank']}: {item['file']}")

    lines.extend([
        "",
        "## Video",
        "",
    ])

    if video_report.get("has_video"):
        lines.append(f"- ready_video: {video_report.get('ready_video')}")
        lines.append(f"- target_size: {video_report.get('target_size')}")
        lines.append(f"- duration_seconds: {video_report.get('duration_seconds')}")
        lines.append(f"- uploaded: {draft_result.get('uploaded_video') is not None}")
    else:
        lines.append("- no video found in Desktop/DRAFT ETSY")

    lines.extend([
        "",
        "## Draft Result",
        "",
        f"- status: {draft_result.get('status')}",
        f"- listing_id: {draft_result.get('listing_id')}",
        f"- listing_url: {draft_result.get('listing_url')}",
        "",
        "## Safety",
        "",
        "- Draft Listing was created only as draft.",
        "- Publish was not called.",
        "- Active listings were read only.",
        "- Existing active listing photos were not deleted.",
        "- Existing active listings were not changed.",
    ])

    all_warnings = (
        product_report.get("warnings", [])
        + content.get("warnings", [])
        + store_learning.get("warnings", [])
        + video_report.get("warnings", [])
    )

    if draft_result.get("video_warning"):
        all_warnings.append(f"Video upload failed: {draft_result['video_warning']}")

    if all_warnings:
        lines.extend(["", "## Warnings", ""])

        for warning in all_warnings:
            lines.append(f"- {warning}")

    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def main():
    product_report = find_draft_inputs()
    shop_memory, memory_warnings = load_shop_memory()
    store_context = learn_from_store(product_report)
    content = generate_product_content(product_report, shop_memory, memory_warnings)
    save_generated_content(product_report, content)
    _, photo_report = process_draft_product_photos(product_report)
    _, video_report = process_draft_product_video(product_report)
    ready_video = video_report.get("ready_video") if video_report.get("has_video") else None
    draft_result = create_draft_from_product(
        product_report, content, store_context, photo_report["ready_photos"], ready_video
    )
    save_json(DRAFT_FOLDER / "etsy_draft_result.json", draft_result)
    write_product_report(product_report, store_context, content, photo_report, video_report, draft_result)
    print("DONE. Etsy Draft created. Review and publish manually.")


if __name__ == "__main__":
    main()

