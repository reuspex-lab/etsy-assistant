import json
from datetime import datetime, timedelta
from pathlib import Path


ACTIVITY_FOLDER = Path("activity_reports")
ACTIVITY_FILE = ACTIVITY_FOLDER / "etsy_activity_plan.json"


DEFAULT_RULES = {
    "new_listing_every_days": 3,
    "seo_refresh_every_days": 14,
    "photo_refresh_every_days": 30,
    "competitor_check_every_days": 7,
    "shop_audit_every_days": 30,
}


def today():
    return datetime.now().date()


def build_activity_plan():
    ACTIVITY_FOLDER.mkdir(parents=True, exist_ok=True)

    current_day = today()

    plan = {
        "created_at": datetime.now().isoformat(),
        "strategy": {
            "goal": "Maintain Etsy shop activity, ranking signals, visual freshness, and SEO relevance.",
            "logic": "The AI manager should keep the shop active by periodically adding new listings, refreshing SEO, updating photos, and checking competitors.",
        },
        "rules": DEFAULT_RULES,
        "next_actions": {
            "new_listing": str(current_day + timedelta(days=DEFAULT_RULES["new_listing_every_days"])),
            "seo_refresh": str(current_day + timedelta(days=DEFAULT_RULES["seo_refresh_every_days"])),
            "photo_refresh": str(current_day + timedelta(days=DEFAULT_RULES["photo_refresh_every_days"])),
            "competitor_check": str(current_day + timedelta(days=DEFAULT_RULES["competitor_check_every_days"])),
            "shop_audit": str(current_day + timedelta(days=DEFAULT_RULES["shop_audit_every_days"])),
        },
        "automation_scope": {
            "ai_can_do": [
                "analyze shop performance",
                "analyze listings",
                "analyze competitors",
                "rewrite titles",
                "rewrite descriptions",
                "rewrite tags",
                "rank photos",
                "reorder gallery",
                "prepare new listing draft",
                "prepare photo style updates",
            ],
            "human_should_provide": [
                "new physical product",
                "raw photos",
                "price confirmation if price is unclear",
                "stock quantity if unknown",
                "shipping limits if changed",
            ],
        },
    }

    with open(ACTIVITY_FILE, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)

    print(f"Создан план активности: {ACTIVITY_FILE}")


def main():
    print("=== ETSY ACTIVITY SCHEDULER ===")
    build_activity_plan()
    print("Готово.")


if __name__ == "__main__":
    main()