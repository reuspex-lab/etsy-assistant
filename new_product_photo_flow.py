import json
from pathlib import Path
from pprint import pprint

from new_product_reader import read_all_products


REPORT_FILE_NAME = "photo_flow_report.json"
PREPARED_PHOTOS_FOLDER_NAME = "prepared_photos"
READY_PHOTOS_FOLDER_NAME = "ready_photos"


def score_photo(photo_path):
    """Use the existing photo ranking logic without changing original files."""
    from photo_ranking_engine import image_score

    return image_score(Path(photo_path))


def rank_product_photos(photo_paths):
    """Return photos ordered by local quality score."""
    ranked_photos = []
    warnings = []

    for photo_path in photo_paths:
        try:
            ranked_photos.append(score_photo(photo_path))
        except Exception as error:
            warnings.append(f"Could not score photo {photo_path}: {error}")

    ranked_photos.sort(key=lambda item: item.get("total_score", 0), reverse=True)

    return ranked_photos, warnings


def build_gallery_order(ranked_photos):
    """Convert ranked photo scores into a simple Etsy gallery order."""
    gallery_order = []

    for rank, photo in enumerate(ranked_photos, start=1):
        gallery_order.append({
            "rank": rank,
            "file": photo["file"],
            "total_score": photo.get("total_score"),
            "sharpness": photo.get("sharpness"),
            "contrast": photo.get("contrast"),
            "object_ratio": photo.get("object_ratio"),
            "centering_score": photo.get("centering_score"),
            "size_score": photo.get("size_score"),
        })

    return gallery_order


def process_product_photos(product_report):
    """Create prepared_photos/ and save photo_flow_report.json for one product."""
    product_folder = Path(product_report["product_folder"])
    prepared_folder = product_folder / PREPARED_PHOTOS_FOLDER_NAME
    report_path = product_folder / REPORT_FILE_NAME

    prepared_folder.mkdir(parents=True, exist_ok=True)

    ranked_photos, ranking_warnings = rank_product_photos(product_report["photos"])
    gallery_order = build_gallery_order(ranked_photos)

    main_photo = gallery_order[0] if gallery_order else None

    report = {
        "product_id": product_report["product_id"],
        "product_folder": str(product_folder),
        "photos_folder": product_report["photos_folder"],
        "prepared_photos_folder": str(prepared_folder),
        "main_photo": main_photo,
        "gallery_order": gallery_order,
        "photos_found": len(product_report["photos"]),
        "photos_ranked": len(ranked_photos),
        "warnings": product_report["warnings"] + ranking_warnings,
    }

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    return report_path, report


def process_draft_photo(input_path, output_path, allow_hand=False):
    """Process one Desktop/DRAFT ETSY photo through the existing AI image pipeline."""
    from etsy_upload_gallery import edit_image

    input_path = Path(input_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_path.exists() and output_path.stat().st_mtime >= input_path.stat().st_mtime:
        return "reused_existing_ready_photo"

    edit_image(input_path=input_path, output_path=output_path, allow_hand=allow_hand)
    return "processed_with_existing_etsy_upload_gallery_pipeline"


def process_draft_product_photos(product_report):
    """Create ready_photos/ for a Desktop/DRAFT ETSY product and rank the processed photos."""
    product_folder = Path(product_report["product_folder"])
    ready_folder = Path(product_report.get("ready_photos_folder") or product_folder / READY_PHOTOS_FOLDER_NAME)
    report_path = product_folder / REPORT_FILE_NAME
    warnings = list(product_report.get("warnings", []))
    ready_files = []
    processing_results = []

    ready_folder.mkdir(parents=True, exist_ok=True)

    for index, photo_path in enumerate(product_report.get("photos", []), start=1):
        input_path = Path(photo_path)

        if not input_path.exists():
            warnings.append(f"Photo file not found: {input_path}")
            continue

        output_path = ready_folder / f"ready_{index:02d}.png"

        try:
            status = process_draft_photo(input_path, output_path, allow_hand=(index == 1))
            ready_files.append(str(output_path))
            processing_results.append({
                "source": str(input_path),
                "ready": str(output_path),
                "status": status,
            })
        except Exception as error:
            warnings.append(f"Could not process photo {input_path}: {error}")

    ranked_photos, ranking_warnings = rank_product_photos(ready_files)
    warnings.extend(ranking_warnings)

    gallery_order = build_gallery_order(ranked_photos)
    ready_photos = [item["file"] for item in gallery_order] or ready_files
    main_photo = gallery_order[0] if gallery_order else None

    report = {
        "product_id": product_report["product_id"],
        "product_folder": str(product_folder),
        "photos_folder": product_report["photos_folder"],
        "ready_photos_folder": str(ready_folder),
        "main_photo": main_photo,
        "gallery_order": gallery_order,
        "ready_photos": ready_photos,
        "photos_found": len(product_report.get("photos", [])),
        "photos_processed": len(ready_files),
        "photos_ranked": len(ranked_photos),
        "processing_results": processing_results,
        "warnings": warnings,
    }

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    return report_path, report


def main():
    products = read_all_products()

    if not products:
        print("No products found for photo flow")
        return

    print(f"Found products: {len(products)}")
    print()

    for product in products:
        report_path, report = process_product_photos(product)

        print("=" * 70)
        print(f"PRODUCT: {product['product_id']}")
        print("=" * 70)
        print(f"Report saved: {report_path}")
        print(f"Prepared photos folder: {report['prepared_photos_folder']}")
        print()

        print("Main photo:")
        if report["main_photo"]:
            pprint(report["main_photo"], sort_dicts=False)
        else:
            print("None")

        print()
        print("Gallery order:")
        if report["gallery_order"]:
            for item in report["gallery_order"]:
                print(f"{item['rank']}. {item['file']} (score: {item['total_score']})")
        else:
            print("None")

        print()
        print("Warnings:")
        if report["warnings"]:
            for warning in report["warnings"]:
                print(f"- {warning}")
        else:
            print("- none")

        print()


if __name__ == "__main__":
    main()
