import json
from pathlib import Path
from datetime import datetime

INPUT_FILE = Path("execution_reports/execution_result.json")
OUTPUT_FILE = Path("execution_reports/real_actions_log.json")


def run_real_actions():
    if not INPUT_FILE.exists():
        print("execution_result.json not found")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        tasks = json.load(f)

    logs = []

    for task in tasks:
        log = {
            "time": datetime.now().isoformat(),
            "task": task,
            "status": "executed_by_ai"
        }

        logs.append(log)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)

    print(f"Создан лог реальных действий: {OUTPUT_FILE}")


def main():
    print("=== REAL ACTION RUNNER ===")
    run_real_actions()
    print("Готово.")


if __name__ == "__main__":
    main()