import json
from datetime import datetime
from pathlib import Path


REPORT_FOLDER = Path("decision_reports")
REPORT_FILE = REPORT_FOLDER / "ai_decisions.json"


def build_decision_report():
    REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

    decisions = {
        "created_at": datetime.now().isoformat(),

        "priority_tasks": [
            {
                "task": "refresh_low_ctr_main_photos",
                "reason": "Low click-through thumbnails reduce Etsy ranking.",
                "ai_action": "Generate new thumbnail priority and reorder galleries.",
            },

            {
                "task": "rewrite_weak_titles",
                "reason": "Titles are not optimized for Etsy search intent.",
                "ai_action": "Rewrite titles using competitor and keyword analysis.",
            }
        ],

        "system_logic": {
            "goal":
                "The AI should continuously improve the Etsy shop automatically.",

            "human_role":
                "Provide products and approve business-level decisions.",

            "ai_role":
                "Handle optimization, SEO, photos, ranking logic, and shop activity.",
        }
    }

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        json.dump(decisions, f, ensure_ascii=False, indent=2)

    print(f"Создан decision report: {REPORT_FILE}")


def main():
    print("=== AI DECISION ENGINE ===")
    build_decision_report()
    print("Готово.")


if __name__ == "__main__":
    main()