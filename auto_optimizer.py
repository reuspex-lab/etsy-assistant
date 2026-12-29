import json
from datetime import datetime
from pathlib import Path


HEALTH_REPORT = Path("listing_health_reports/listing_health_report.json")
OUTPUT_FOLDER = Path("optimization_reports")
OUTPUT_FILE = OUTPUT_FOLDER / "auto_optimization_plan.json"


def build_optimization_plan():
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    if not HEALTH_REPORT.exists():
        print("Не найден listing_health_report.json")
        print("Сначала запусти: py listing_health_analyzer.py")
        return

    with open(HEALTH_REPORT, "r", encoding="utf-8") as f:
        health_data = json.load(f)

    optimization_plan = {
        "created_at": datetime.now().isoformat(),
        "goal": "Automatically improve weak Etsy listings using AI decisions.",
        "actions": [],
    }

    for listing in health_data.get("listings", []):
        listing_id = listing.get("listing_id")
        priority = listing.get("priority")
        actions = [
            action for action in listing.get("recommended_ai_actions", [])
            if action
        ]

        if not actions:
            continue

        optimization_plan["actions"].append({
            "listing_id": listing_id,
            "priority": priority,
            "health_score": listing.get("total_score"),
            "actions": actions,
            "status": "planned",
        })

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(optimization_plan, f, ensure_ascii=False, indent=2)

    print(f"Создан план автооптимизации: {OUTPUT_FILE}")
    print(f"Задач к оптимизации: {len(optimization_plan['actions'])}")


def main():
    print("=== AUTO OPTIMIZER ===")
    build_optimization_plan()
    print("Готово.")


if __name__ == "__main__":
    main()