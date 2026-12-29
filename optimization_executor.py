import json
from datetime import datetime
from pathlib import Path


PLAN_FILE = Path("optimization_reports/auto_optimization_plan.json")
OUTPUT_FOLDER = Path("execution_reports")
OUTPUT_FILE = OUTPUT_FOLDER / "optimization_execution_plan.json"


def main():
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    if not PLAN_FILE.exists():
        print("Не найден auto_optimization_plan.json")
        print("Сначала запусти: py auto_optimizer.py")
        return

    with open(PLAN_FILE, "r", encoding="utf-8") as f:
        plan = json.load(f)

    execution = {
        "created_at": datetime.now().isoformat(),
        "mode": "production_planning",
        "goal": "Prepare executable AI actions for Etsy listing optimization.",
        "tasks": []
    }

    for item in plan.get("actions", []):
        listing_id = item.get("listing_id")
        for action in item.get("actions", []):
            execution["tasks"].append({
                "listing_id": listing_id,
                "action": action,
                "priority": item.get("priority"),
                "status": "ready",
            })

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(execution, f, ensure_ascii=False, indent=2)

    print(f"Создан execution plan: {OUTPUT_FILE}")
    print(f"Готовых задач: {len(execution['tasks'])}")


if __name__ == "__main__":
    main()