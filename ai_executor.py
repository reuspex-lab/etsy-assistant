import json
from pathlib import Path


PLAN_FILE = Path("optimization_reports/auto_optimization_plan.json")
RESULT_FILE = Path("execution_reports/execution_result.json")


def execute_tasks():
    if not PLAN_FILE.exists():
        print("Нет optimization плана.")
        return

    with open(PLAN_FILE, "r", encoding="utf-8") as f:
        plan = json.load(f)

    results = []

    for item in plan.get("optimizations", []):
        listing_id = item["listing_id"]

        result = {
            "listing_id": listing_id,
            "status": "executed",
            "actions": item["actions"]
        }

        print(f"AI обработал listing: {listing_id}")

        results.append(result)

    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(RESULT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"Создан execution result: {RESULT_FILE}")


def main():
    print("=== AI EXECUTOR ===")
    execute_tasks()
    print("Готово.")


if __name__ == "__main__":
    main()